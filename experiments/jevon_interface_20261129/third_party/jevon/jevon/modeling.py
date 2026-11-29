"""Jevon: a System-One decision model with a spatial planner.

Contract (identical to Jev/NanoJev): a request carries states, each with a map
of typed questions -- ``choice`` over 2..255 dynamic candidates, ``boolean``
over a proposition, ``score`` over 2..10 ordered levels.  Every question returns
a complete probability distribution and nothing is decoded token by token.

Three things differ from NanoJev's implementation:

1. **Shared prefix.**  NanoJev re-encodes the whole state once per candidate.
   Here the state and question are encoded once and candidates cross-attend to
   that encoding, so cost is ``|prefix| + K*|candidate|`` rather than
   ``K*(|prefix| + |candidate|)``.
2. **Structured board input.**  A 50x50 maze flattened into ASCII puts
   vertically adjacent cells 51 tokens apart.  Jevon reads the board as a
   ``(C, H, W)`` tensor through :class:`~jevon.planner.SpatialPlanner`, which
   has the 2D adjacency built in.
3. **Anchored candidates.**  A candidate that names a cell carries that cell's
   coordinate, so the scoring head reads the planner's feature for exactly the
   cell the candidate would move to.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import torch
from torch import nn
import torch.nn.functional as F

from .planner import MinPlusField, SpatialPlanner, default_iterations

QUESTION_TYPES: tuple[str, ...] = ("choice", "boolean", "score")
TYPE_INDEX = {name: i for i, name in enumerate(QUESTION_TYPES)}


@dataclass
class JevonConfig:
    vocab_size: int = 4096
    d_model: int = 384
    n_heads: int = 6
    prefix_layers: int = 6
    candidate_layers: int = 2
    set_layers: int = 2
    ffn_mult: int = 4
    dropout: float = 0.1
    max_prefix_len: int = 320
    max_candidate_len: int = 48
    # Spatial planner
    grid_channels: int = 8
    planner_dim: int = 96
    planner_blocks: int = 2
    planner_grad_steps: int = 8
    local_patch: int = 5
    use_planner: bool = True
    # Let the text side read the planner's own distance/reach read-out at
    # the cells it gathers, instead of re-deriving it from raw features.
    expose_field: bool = False
    # Read the distance off a min-plus recurrence instead of a 1x1 conv, which
    # makes the field a genuine shortest-path distance and so traversable by
    # construction. Pairs with --field-target linear; see MinPlusField.
    min_plus_field: bool = False

    def to_dict(self) -> dict:
        return dict(self.__dict__)


def _mha(d_model: int, n_heads: int, dropout: float) -> nn.MultiheadAttention:
    return nn.MultiheadAttention(d_model, n_heads, dropout=dropout, batch_first=True)


class EncoderLayer(nn.Module):
    """Pre-norm self-attention block, optionally with cross-attention."""

    def __init__(self, cfg: JevonConfig, cross: bool = False):
        super().__init__()
        d = cfg.d_model
        self.norm_self = nn.LayerNorm(d)
        self.self_attn = _mha(d, cfg.n_heads, cfg.dropout)
        self.cross = cross
        if cross:
            self.norm_q = nn.LayerNorm(d)
            self.norm_kv = nn.LayerNorm(d)
            self.cross_attn = _mha(d, cfg.n_heads, cfg.dropout)
        self.norm_ffn = nn.LayerNorm(d)
        self.ffn = nn.Sequential(
            nn.Linear(d, d * cfg.ffn_mult), nn.GELU(),
            nn.Dropout(cfg.dropout), nn.Linear(d * cfg.ffn_mult, d),
        )
        self.drop = nn.Dropout(cfg.dropout)

    def forward(self, x, pad_mask=None, memory=None, memory_pad_mask=None):
        h = self.norm_self(x)
        attn, _ = self.self_attn(h, h, h, key_padding_mask=pad_mask, need_weights=False)
        x = x + self.drop(attn)
        if self.cross and memory is not None:
            q = self.norm_q(x)
            kv = self.norm_kv(memory)
            attn, _ = self.cross_attn(q, kv, kv, key_padding_mask=memory_pad_mask,
                                      need_weights=False)
            x = x + self.drop(attn)
        return x + self.drop(self.ffn(self.norm_ffn(x)))


class JevonModel(nn.Module):
    def __init__(self, cfg: JevonConfig):
        super().__init__()
        self.cfg = cfg
        d = cfg.d_model
        self.token_embed = nn.Embedding(cfg.vocab_size, d, padding_idx=0)
        self.prefix_pos = nn.Embedding(cfg.max_prefix_len, d)
        self.candidate_pos = nn.Embedding(cfg.max_candidate_len, d)
        self.type_embed = nn.Embedding(len(QUESTION_TYPES), d)
        self.drop = nn.Dropout(cfg.dropout)

        self.prefix_layers = nn.ModuleList(
            EncoderLayer(cfg) for _ in range(cfg.prefix_layers))
        self.prefix_norm = nn.LayerNorm(d)
        self.candidate_layers = nn.ModuleList(
            EncoderLayer(cfg, cross=True) for _ in range(cfg.candidate_layers))
        self.candidate_norm = nn.LayerNorm(d)
        self.candidate_pool = nn.Linear(d, 1)

        if cfg.use_planner:
            self.planner = SpatialPlanner(cfg.grid_channels, cfg.planner_dim,
                                          cfg.planner_blocks)
            gathered = cfg.planner_dim + (2 if cfg.expose_field else 0)
            self.gathered_dim = gathered
            self.grid_to_text = nn.Linear(gathered, d)
            self.grid_token_type = nn.Embedding(4, d)   # pooled / focus / target / patch
            self.anchor_proj = nn.Sequential(
                nn.Linear(gathered * 3, d), nn.GELU(), nn.Linear(d, d))
            # Dense read-out used only as a training signal: channel 0 is the
            # squashed distance to the target, channel 1 a reachability logit.
            # Every free cell supervises the recurrence, so the planner learns
            # a real value function instead of whatever the sparse decision
            # questions happen to reward.
            self.field_head = nn.Conv2d(cfg.planner_dim, 2, 1)
            # The min-plus head is a read-out, not a replacement. Its output
            # matches BFS at initialisation, so a field loss on it is ~0 from
            # step one and its zero-initialised cost conv passes no gradient
            # back -- which would quietly retire the dense planner supervision
            # section 3 exists to provide. Keeping the conv head supervised
            # preserves that signal; the min-plus head is what gets read.
            self.min_plus = (MinPlusField(cfg.planner_dim)
                             if cfg.min_plus_field else None)
        else:
            self.planner = None
            self.field_head = None
            self.min_plus = None

        feature_dim = d * 2
        self.score_head = nn.Sequential(
            nn.LayerNorm(feature_dim), nn.Linear(feature_dim, d), nn.GELU(),
            nn.Linear(d, 1))
        self.set_layers = nn.ModuleList(
            EncoderLayer(cfg) for _ in range(cfg.set_layers))
        self.set_norm = nn.LayerNorm(d)
        self.set_out = nn.Linear(d, 1)
        nn.init.zeros_(self.set_out.weight)
        nn.init.zeros_(self.set_out.bias)
        self.count_embed = nn.Linear(1, d)

        self.apply(self._init)

    @staticmethod
    def _init(module: nn.Module) -> None:
        if isinstance(module, nn.Linear):
            nn.init.normal_(module.weight, std=0.02)
            if module.bias is not None:
                nn.init.zeros_(module.bias)
        elif isinstance(module, nn.Embedding):
            nn.init.normal_(module.weight, std=0.02)

    # ------------------------------------------------------------------
    # Channel 2 is the agent/head cell. It is withheld from the planner so the
    # field it computes describes the *board* -- distance to the goal, reachable
    # space around the food -- and not the agent. Two things follow: a maze field
    # stays valid for a whole episode and can be computed once, and the readout
    # below is forced to locate the agent by gathering cells rather than by
    # memorising a position-specific shortcut.
    FOCUS_CHANNEL = 2

    def encode_boards(self, boards, passable, iterations, grad_steps=None):
        if self.planner is None or boards is None:
            return None
        boards = boards.clone()
        boards[:, self.FOCUS_CHANNEL] = 0.0
        return self.planner(
            boards, passable, iterations=iterations,
            grad_steps=self.cfg.planner_grad_steps if grad_steps is None else grad_steps)

    def predict_field(self, cells: torch.Tensor, board: Optional[torch.Tensor] = None,
                      passable: Optional[torch.Tensor] = None, *,
                      iterations: Optional[int] = None,
                      grad_steps: Optional[int] = None) -> torch.Tensor:
        """(S, P, H, W) planner features -> (S, 2, H, W) distance / reach.

        This is the *read-out*: what the controller descends and what
        ``expose_field`` shows the text side. :meth:`supervised_field` is the
        one the field loss trains. They are the same conv head unless
        ``min_plus_field`` is set.

        ``board`` and ``passable`` are required only by the min-plus head, which
        needs the walls and the goal to run its recurrence over. The conv head
        ignores them, so existing callers keep working unchanged.
        """
        if self.min_plus is None:
            return self.field_head(cells)
        if board is None or passable is None:
            raise ValueError(
                "min_plus_field needs the board and passable mask; pass them to "
                "predict_field(cells, board, passable)")
        steps = iterations or default_iterations(min(board.shape[-2:]))
        return self.min_plus(
            cells, board, passable, iterations=steps,
            grad_steps=(self.cfg.planner_grad_steps if grad_steps is None
                        else grad_steps))

    def supervised_field(self, cells: torch.Tensor) -> torch.Tensor:
        """The field head the loss trains, which is always the conv one.

        Its job is to keep dense gradient flowing into the recurrence, so it
        stays on even when the min-plus read-out makes its output redundant for
        the controller.
        """
        return self.field_head(cells)

    def _readable(self, cells: torch.Tensor, board: Optional[torch.Tensor] = None,
                  passable: Optional[torch.Tensor] = None) -> torch.Tensor:
        """Planner features as the text side sees them.

        The field head is trained on every free cell, so its output is the most
        distilled form of exactly what the distance question asks.  Without this
        the transformer has to re-learn that same linear map from the raw
        planner features, through a far sparser signal.

        Computed once per forward pass and threaded to both gather sites.  The
        min-plus head runs a T-step recurrence, and T is in the hundreds, so
        recomputing it per site was pure duplicated work.
        """
        if not self.cfg.expose_field:
            return cells
        return torch.cat([cells, self.predict_field(cells, board, passable)], dim=1)

    def _grid_tokens(self, cells, question_state, focus, target):
        """Board summary tokens prepended to each question's prefix.

        ``cells``  (S, P, H, W) planner features
        ``focus``  (Q, 2) the agent/head cell; ``target`` (Q, 2) goal/food cell.
        """
        q_cells = cells[question_state]                      # (Q, P, H, W)
        flat = q_cells.flatten(2)                             # (Q, P, HW)
        pooled = torch.stack([flat.mean(-1), flat.amax(-1)], dim=1)   # (Q, 2, P)
        focus_vec = self._gather_cells(q_cells, focus).unsqueeze(1)
        target_vec = self._gather_cells(q_cells, target).unsqueeze(1)
        patch = self._gather_patch(q_cells, focus, self.cfg.local_patch)

        tokens = torch.cat([pooled, focus_vec, target_vec, patch], dim=1)
        tokens = self.grid_to_text(tokens)
        kinds = torch.tensor(
            [0, 0, 1, 2] + [3] * patch.shape[1], device=tokens.device)
        return tokens + self.grid_token_type(kinds).unsqueeze(0)

    @staticmethod
    def _gather_cells(cells, coords):
        """``cells`` (Q, P, H, W), ``coords`` (Q, 2) -> (Q, P). Negative rows give zeros."""
        q, p, h, w = cells.shape
        rows = coords[:, 0].clamp(0, h - 1)
        cols = coords[:, 1].clamp(0, w - 1)
        index = (rows * w + cols).view(q, 1, 1).expand(q, p, 1)
        out = cells.flatten(2).gather(2, index).squeeze(2)
        return out * (coords[:, :1] >= 0).to(out.dtype)

    @staticmethod
    def _gather_patch(cells, centre, patch):
        q, p, h, w = cells.shape
        radius = patch // 2
        offsets = torch.arange(-radius, radius + 1, device=cells.device)
        dr = offsets.view(-1, 1).expand(patch, patch).reshape(-1)
        dc = offsets.view(1, -1).expand(patch, patch).reshape(-1)
        rows = (centre[:, :1] + dr.view(1, -1))
        cols = (centre[:, 1:2] + dc.view(1, -1))
        inside = ((rows >= 0) & (rows < h) & (cols >= 0) & (cols < w)).unsqueeze(-1)
        index = (rows.clamp(0, h - 1) * w + cols.clamp(0, w - 1))
        index = index.unsqueeze(1).expand(q, p, patch * patch)
        out = cells.flatten(2).gather(2, index).transpose(1, 2)      # (Q, patch^2, P)
        return out * inside.to(out.dtype)

    # ------------------------------------------------------------------
    def forward(self, batch: dict, *, iterations: Optional[int] = None,
                grad_steps: Optional[int] = None,
                cells: Optional[torch.Tensor] = None) -> torch.Tensor:
        """Returns candidate logits of shape ``(Q, Kmax)``, padded with -1e9.

        ``cells`` lets a caller supply a planner field computed earlier.  A maze
        field depends only on walls and goal, so an episode computes it once and
        reuses it for every step.
        """
        cfg = self.cfg
        prefix_ids = batch["prefix_ids"]                 # (Q, Lp)
        cand_ids = batch["candidate_ids"]                # (Q, K, Lc)
        cand_valid = batch["candidate_valid"]            # (Q, K) bool
        q, kmax, lc = cand_ids.shape
        device = prefix_ids.device

        if cells is None and cfg.use_planner and batch.get("boards") is not None:
            steps = iterations or default_iterations(int(batch["board_size"].max()))
            cells = self.encode_boards(batch["boards"], batch["passable"], steps, grad_steps)

        # --- prefix ---------------------------------------------------
        positions = torch.arange(prefix_ids.shape[1], device=device)
        x = self.token_embed(prefix_ids) + self.prefix_pos(positions).unsqueeze(0)
        x = x + self.type_embed(batch["question_type"]).unsqueeze(1)
        prefix_pad = prefix_ids.eq(0)
        readable = (self._readable(cells, batch.get("boards"), batch.get("passable"))
                    if cells is not None else None)
        if cells is not None:
            grid_tokens = self._grid_tokens(
                readable, batch["question_state"], batch["focus"], batch["target"])
            x = torch.cat([grid_tokens, x], dim=1)
            prefix_pad = torch.cat(
                [torch.zeros(q, grid_tokens.shape[1], dtype=torch.bool, device=device),
                 prefix_pad], dim=1)
        x = self.drop(x)
        for layer in self.prefix_layers:
            x = layer(x, pad_mask=prefix_pad)
        memory = self.prefix_norm(x)

        # --- candidates cross-attend to the shared prefix --------------
        positions = torch.arange(lc, device=device)
        c = self.token_embed(cand_ids) + self.candidate_pos(positions).view(1, 1, lc, -1)
        c = self.drop(c).reshape(q * kmax, lc, cfg.d_model)
        cand_pad = cand_ids.eq(0).reshape(q * kmax, lc)
        # A fully padded row would make softmax produce NaNs; let it see slot 0.
        empty = cand_pad.all(dim=1)
        cand_pad = cand_pad.clone()
        cand_pad[empty, 0] = False
        mem = memory.unsqueeze(1).expand(q, kmax, memory.shape[1], cfg.d_model)
        mem = mem.reshape(q * kmax, memory.shape[1], cfg.d_model)
        mem_pad = prefix_pad.unsqueeze(1).expand(q, kmax, prefix_pad.shape[1])
        mem_pad = mem_pad.reshape(q * kmax, prefix_pad.shape[1])
        for layer in self.candidate_layers:
            c = layer(c, pad_mask=cand_pad, memory=mem, memory_pad_mask=mem_pad)
        c = self.candidate_norm(c)

        weights = self.candidate_pool(c).masked_fill(cand_pad.unsqueeze(-1), -1e9)
        pooled = (c * weights.softmax(dim=1)).sum(dim=1).reshape(q, kmax, cfg.d_model)

        # --- anchor the candidate on the cell it would move to ---------
        if cells is not None:
            anchors = batch["anchors"]                              # (Q, K, 2)
            q_cells = readable[batch["question_state"]]
            flat_anchor = anchors.reshape(q * kmax, 2)
            rep = q_cells.repeat_interleave(kmax, dim=0)
            anchor_vec = self._gather_cells(rep, flat_anchor).reshape(q, kmax, -1)
            focus_vec = self._gather_cells(q_cells, batch["focus"]).unsqueeze(1)
            target_vec = self._gather_cells(q_cells, batch["target"]).unsqueeze(1)
            pooled = pooled + self.anchor_proj(torch.cat([
                anchor_vec,
                anchor_vec - focus_vec.expand_as(anchor_vec),
                target_vec.expand_as(anchor_vec),
            ], dim=-1))

        # --- set reasoning over the live candidate set -----------------
        count = cand_valid.sum(-1, keepdim=True).clamp(min=1).float().log()
        h = pooled + self.count_embed(count).unsqueeze(1)
        set_pad = ~cand_valid
        set_pad = set_pad.clone()
        set_pad[set_pad.all(dim=1), 0] = False
        for layer in self.set_layers:
            h = layer(h, pad_mask=set_pad)
        h = self.set_norm(h)
        delta = self.set_out(h).squeeze(-1)

        base = self.score_head(torch.cat([pooled, h], dim=-1)).squeeze(-1)
        logits = base + delta

        # Boolean questions carry one semantic path; its logit pairs with a
        # fixed zero so the distribution is [P(false), P(true)].
        is_boolean = batch["question_type"].eq(TYPE_INDEX["boolean"])
        if is_boolean.any():
            paired = torch.stack([torch.zeros_like(logits[:, 0]), logits[:, 0]], dim=-1)
            padded = F.pad(paired, (0, max(kmax - 2, 0)), value=-1e9)[:, :kmax]
            logits = torch.where(is_boolean.unsqueeze(-1), padded, logits)

        return logits.masked_fill(~cand_valid, -1e9)

    def num_parameters(self) -> int:
        return sum(p.numel() for p in self.parameters())
