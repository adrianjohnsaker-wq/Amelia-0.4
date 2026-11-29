"""Loading a checkpoint and answering decision requests."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Optional, Sequence

import torch

from . import grid as gridmod
from .data import QuestionSample, StateSample, collate
from .modeling import JevonConfig, JevonModel
from .planner import default_iterations
from .tokenizer import JevonTokenizer


# The order `benchmark.sh` and `record.sh` also use. `balanced.pt` is selected
# on min(maze_action, snake_action) and `best.pt` on aggregate eval loss, which
# the boolean questions outnumber the action questions in badly enough that a
# checkpoint which had stopped playing snake once held the lowest loss in the
# run -- so every number this repo ships comes from `balanced.pt`, and the
# README argues the case at length. The scripts nonetheless defaulted
# `--weights` to `best.pt`, handing anyone who read `--help` the checkpoint the
# documentation exists to argue against, and quietly disagreeing with RESULTS.md.
PREFERRED_WEIGHTS = ("balanced.pt", "best.pt")

# Defined here rather than in `hub.py` because the error below names it and
# `hub` imports this module; one spelling, no cycle.
REPO_ID = "lewislululu/jevon"

# The first line of a Git LFS pointer file.
LFS_POINTER = b"version https://git-lfs.github.com/spec/v1"


def _is_lfs_pointer(path: Path) -> bool:
    """True for a checkpoint that was cloned without Git LFS.

    This is the one failure a published repo produces that a local one never
    does, and it does not look like a missing file: the path exists, and holds
    ~130 bytes of text naming the object that should have been fetched.
    `torch.load` on that dies inside the zip reader with a message about a
    central directory, which says nothing about the cause -- and the cause is
    one command.
    """
    if path.stat().st_size > 1024:               # a real checkpoint is ~80MB
        return False
    with path.open("rb") as handle:
        return handle.read(len(LFS_POINTER)) == LFS_POINTER


def resolve_weights(checkpoint_dir: str | Path,
                    name: str | None = None) -> Path:
    """The checkpoint file to load, preferring the one the docs describe.

    `name` names one explicitly; without it the first of PREFERRED_WEIGHTS
    that exists wins, so a run trained before `balanced.pt` existed still
    loads.
    """
    path = Path(checkpoint_dir)
    wanted = (name,) if name else PREFERRED_WEIGHTS
    for candidate in wanted:
        target = path / candidate
        if target.is_file():
            if _is_lfs_pointer(target):
                raise FileNotFoundError(
                    f"{target} is a Git LFS pointer, not a checkpoint -- this "
                    f"clone was made without LFS. Run `git lfs install && git "
                    f"lfs pull`, or fetch the file from "
                    f"https://huggingface.co/{REPO_ID}.")
            return target

    # A bare FileNotFoundError names the path but not the reason, and the
    # reason is the non-obvious half. Which reason it is depends on where the
    # reader got this directory: the published run carries both checkpoints,
    # so reaching this line means either LFS was never pulled or this is a run
    # they trained themselves.
    have = sorted(q.name for q in path.glob("*.pt"))
    tried = " or ".join(str(path / c) for c in wanted)
    raise FileNotFoundError(
        f"no weights at {tried}. The published run ships `balanced.pt` and "
        f"`best.pt` through Git LFS: on a clone, `git lfs pull` fetches them. "
        f"Otherwise train one with `scripts/train.py --out runs/my-run`, or "
        f"point --checkpoint at a run that has them."
        + (f" This directory has: {', '.join(have)}." if have else ""))


class JevonRunner:
    """A loaded model plus the glue that turns states into distributions."""

    def __init__(self, checkpoint_dir: str | Path, device: str = "mps",
                 weights: str | None = None):
        path = Path(checkpoint_dir)
        chosen = resolve_weights(path, weights)
        cfg_dict = json.loads((path / "config.json").read_text())
        self.cfg = JevonConfig(**cfg_dict)
        self.tokenizer = JevonTokenizer.load(path / "tokenizer.json")
        usable = device != "mps" or torch.backends.mps.is_available()
        self.device = torch.device(device if usable else "cpu")
        self.model = JevonModel(self.cfg).to(self.device)
        self.weights = chosen.name
        state = torch.load(chosen, map_location=self.device, weights_only=True)
        self.model.load_state_dict(state)
        self.model.eval()
        self._field_cache: dict[bytes, torch.Tensor] = {}
        self.planner_calls = 0
        self.planner_cache_hits = 0

    def reset_cache(self) -> None:
        self._field_cache.clear()

    def _fields(self, batch: dict, steps: int) -> Optional[torch.Tensor]:
        """Planner fields for the batch, reusing any already computed.

        The planner never sees the agent, so a maze board hashes to the same key
        for every step of an episode and the field is computed once.  Snake
        boards change each tick and simply miss.
        """
        if self.model.planner is None or batch.get("boards") is None:
            return None
        boards, passable = batch["boards"], batch["passable"]
        probe = boards.clone()
        probe[:, self.model.FOCUS_CHANNEL] = 0.0
        out, missing = [None] * boards.shape[0], []
        keys = []
        for i in range(boards.shape[0]):
            key = hashlib.blake2b(
                probe[i].to(torch.float16).cpu().numpy().tobytes()
                + steps.to_bytes(4, "big"), digest_size=16).digest()
            keys.append(key)
            cached = self._field_cache.get(key)
            if cached is None:
                missing.append(i)
            else:
                out[i] = cached
                self.planner_cache_hits += 1
        if missing:
            self.planner_calls += len(missing)
            index = torch.tensor(missing, device=boards.device)
            computed = self.model.encode_boards(
                boards[index], passable[index], steps, 0)
            for slot, i in enumerate(missing):
                field = computed[slot]
                out[i] = field
                if len(self._field_cache) < 64:
                    self._field_cache[keys[i]] = field
        return torch.stack(out, dim=0)

    @torch.no_grad()
    def distance_field(self, state: StateSample, *,
                       iterations: Optional[int] = None) -> torch.Tensor:
        """The model's own predicted distance-to-target for every cell.

        This is the planner's training read-out, reused at play time. It costs
        nothing extra during an episode: the field does not depend on the agent,
        so the cache that serves ``answer`` serves this too.
        """
        batch = collate([state], self.tokenizer, device=self.device)
        steps = iterations or default_iterations(int(batch["board_size"].max()))
        cells = self._fields(batch, steps)
        if cells is None:
            raise RuntimeError("checkpoint has no planner")
        with torch.no_grad():
            return self.model.predict_field(
                cells, batch["boards"], batch["passable"],
                iterations=steps)[0, 0].float().cpu()

    def answer(self, states: Sequence[StateSample], *,
               iterations: Optional[int] = None) -> list[dict]:
        """Score every question on every state in a single batched pass."""
        batch = collate(states, self.tokenizer, device=self.device)
        steps = iterations or default_iterations(int(batch["board_size"].max()))
        cells = self._fields(batch, steps)
        logits = self.model(batch, iterations=steps, grad_steps=0, cells=cells)
        probs = logits.float().softmax(-1).cpu()
        out = []
        for row, meta in enumerate(batch["meta"]):
            ids = meta["candidate_ids"]
            if meta["type"] == "boolean":
                names = ["false", "true"]
                values = probs[row, :2].tolist()
            else:
                names = list(ids)
                values = probs[row, : len(ids)].tolist()
            total = sum(values) or 1.0
            distribution = {n: v / total for n, v in zip(names, values)}
            record = {
                "uid": meta["uid"], "question": meta["question"],
                "type": meta["type"], "probabilities": distribution,
                "choice": max(distribution, key=distribution.get),
                "target": meta["probs"],
            }
            if meta["type"] == "score":
                k = len(names)
                record["expected_score"] = sum(
                    i / max(k - 1, 1) * distribution[n] for i, n in enumerate(names))
            out.append(record)
        return out


def maze_state_sample(state, *, uid: str = "live") -> StateSample:
    from envs import maze as mz

    profile = mz.question_profile(state)
    board, focus, target = gridmod.encode_maze(state)
    return _assemble(profile, board, focus, target, mz.render_header(state),
                     mz.render_ascii(state), uid, "maze", state.size, state.topology)


def snake_state_sample(state, *, uid: str = "live") -> StateSample:
    from envs import snake as sk

    profile = sk.question_profile(state)
    board, focus, target = gridmod.encode_snake(state)
    return _assemble(profile, board, focus, target, sk.render_header(state),
                     sk.render_ascii(state), uid, "snake", state.size, "snake")


def _assemble(profile, board, focus, target, header, ascii_board, uid, game, size,
              topology) -> StateSample:
    questions = []
    for name, question in profile["questions"].items():
        qtype = question["type"]
        anchors_map = question.get("anchors") or {}
        if qtype == "choice":
            ids = list(question["criteria"])
            texts = [question["criteria"][k] for k in ids]
            anchors = [anchors_map.get(k) for k in ids]
            probs = [0.0] * len(ids)
        elif qtype == "boolean":
            ids, texts = ["true"], ["The proposition is true."]
            anchors = [anchors_map.get("true")]
            probs = [0.0, 0.0]
        else:
            levels = question["criteria"]
            ids = [str(i) for i in range(len(levels))]
            texts, anchors = list(levels), [None] * len(levels)
            probs = [0.0] * len(levels)
        target_row = profile["targets"].get(name)
        if target_row is not None:
            if qtype == "choice":
                probs = [float(target_row["probs"].get(k, 0.0)) for k in ids]
            elif qtype == "boolean":
                probs = [float(target_row["probs"]["false"]),
                         float(target_row["probs"]["true"])]
            else:
                probs = [0.0] * len(ids)
                probs[int(target_row["level"])] = 1.0
        questions.append(QuestionSample(name, qtype, question["instructions"], ids,
                                        texts, anchors, probs))
    return StateSample(uid, game, "live", size, topology, board, focus, target,
                       header, ascii_board, questions)
