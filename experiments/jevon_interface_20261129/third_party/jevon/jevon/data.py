"""Sampling, paraphrasing, and collation of decision records.

Both games are procedural, so training draws from an endless seeded stream
rather than a fixed file.  Splits are decided by the map seed: a maze or Snake
episode belongs to exactly one split for the whole run, and evaluation seeds are
never sampled during training.  Board sizes held out for OOD are never sampled
during training either, which is what makes the size-generalisation claim mean
something.
"""
from __future__ import annotations

import json
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, Optional, Sequence

import torch

from . import grid as gridmod
from .modeling import TYPE_INDEX

SPLITS = ("train", "val", "test")


def split_for_seed(seed: int) -> str:
    """Deterministic, collision-free assignment of a map seed to a split."""
    bucket = seed % 10
    if bucket < 8:
        return "train"
    return "val" if bucket == 8 else "test"


@dataclass
class QuestionSample:
    name: str
    qtype: str
    instructions: str
    candidate_ids: list[str]
    candidate_texts: list[str]
    anchors: list[Optional[tuple[int, int]]]
    probs: list[float]


@dataclass
class StateSample:
    uid: str
    game: str
    split: str
    size: int
    topology: str
    board: torch.Tensor
    focus: tuple[int, int]
    target: tuple[int, int]
    header: str
    ascii_board: str
    questions: list[QuestionSample] = field(default_factory=list)
    # Dense supervision for the planner: BFS distance from ``target`` to every
    # cell, -1 where blocked or unreachable. One question per state is far too
    # little signal to teach a several-hundred-step recurrence; this is ~size^2.
    dist_field: Optional[torch.Tensor] = None


# --------------------------------------------------------------------------
# Instruction paraphrasing
# --------------------------------------------------------------------------
# Jevon-S learns its vocabulary from this corpus, so it would happily overfit a
# single phrasing of every question. Paraphrasing at sample time forces the
# decision to depend on the board rather than on a memorised string.

_PREFIXES = ("", "Task: ", "Decide: ", "Question: ", "Please decide. ", "Read the board. ")
_SUFFIXES = ("", " Answer with a probability for each option.",
             " Weigh the options carefully.", " Ties should share probability evenly.",
             " Report your confidence.")


def paraphrase(text: str, rng: random.Random) -> str:
    return f"{rng.choice(_PREFIXES)}{text}{rng.choice(_SUFFIXES)}"


# --------------------------------------------------------------------------
# Samplers
# --------------------------------------------------------------------------

def _questions_from_profile(profile: dict, rng: random.Random,
                            augment: bool) -> list[QuestionSample]:
    out: list[QuestionSample] = []
    for name, question in profile["questions"].items():
        target = profile["targets"].get(name)
        if target is None:
            continue
        qtype = question["type"]
        anchors_map = question.get("anchors") or {}
        if qtype == "choice":
            ids = list(question["criteria"])
            texts = [question["criteria"][key] for key in ids]
            probs = [float(target["probs"].get(key, 0.0)) for key in ids]
            anchors = [anchors_map.get(key) for key in ids]
        elif qtype == "boolean":
            # One semantic path, scored against an implicit zero logit.
            ids, texts = ["true"], ["The proposition is true."]
            probs = [float(target["probs"]["false"]), float(target["probs"]["true"])]
            anchors = [anchors_map.get("true")]
        else:
            levels = question["criteria"]
            ids = [str(i) for i in range(len(levels))]
            texts = list(levels)
            probs = [0.0] * len(levels)
            probs[int(target["level"])] = 1.0
            anchors = [None] * len(levels)
        total = sum(probs)
        if total <= 0:
            continue
        probs = [p / total for p in probs]
        instructions = question["instructions"]
        if augment:
            instructions = paraphrase(instructions, rng)
        out.append(QuestionSample(name, qtype, instructions, ids, texts, anchors, probs))
    return out


def sample_maze_state(seed: int, size: int, topology: str, rng: random.Random,
                      augment: bool = True) -> Optional[StateSample]:
    from envs import maze as mz

    state = mz.generate_maze(size, topology, seed)
    # Walk the agent to a random reachable cell so training sees mid-episode
    # states, not only the start. Positions come from BFS, never from rollouts.
    distances = mz.bfs_distances(size, state.walls, state.position)
    reachable = [cell for cell, d in distances.items() if d < mz.UNREACHABLE]
    if len(reachable) > 1:
        state.position = rng.choice(reachable)
        state.visited = {state.position}
    if state.position == state.goal:
        return None
    profile = mz.question_profile(state)
    questions = _questions_from_profile(profile, rng, augment)
    if not questions:
        return None
    board, focus, target = gridmod.encode_maze(state)
    return StateSample(
        dist_field=gridmod.bfs_field(board, target),
        uid=f"maze:{topology}:{size}:{seed}:{state.position[0]}_{state.position[1]}",
        game="maze", split=split_for_seed(seed), size=size, topology=topology,
        board=board, focus=focus, target=target,
        header=mz.render_header(state), ascii_board=mz.render_ascii(state),
        questions=questions)


def sample_snake_state(seed: int, size: int, rng: random.Random,
                       augment: bool = True, max_advance: int = 220
                       ) -> Optional[StateSample]:
    from envs import snake as sk

    # Half the states come from play, half from directly constructed bodies.
    # Oracle play gives realistic positions but, being a good policy, it almost
    # never produces a cramped board -- which is exactly where the survival and
    # room questions carry their signal. Constructed walks cover that half of
    # the state space at a fraction of the cost of rolling out to it.
    if rng.random() < 0.5:
        target = max(3, int(size * size * rng.uniform(0.04, 0.45)))
        state = sk.random_state(size, target, rng)
        if state is None:
            return None
    else:
        state = sk.new_game(size, seed)
        steps = rng.randrange(0, max_advance)
        for _ in range(steps):
            if not state.alive:
                break
            probs, _ = sk.oracle_action_distribution(state)
            if not probs:
                break
            actions = list(probs)
            if rng.random() < 0.15:
                action = rng.choice(state.candidate_actions())
            else:
                action = max(actions, key=lambda a: probs[a])
            state.step(action)
    if not state.alive or len(state.candidate_actions()) < 1:
        return None
    profile = sk.question_profile(state)
    questions = _questions_from_profile(profile, rng, augment)
    if not questions:
        return None
    board, focus, target = gridmod.encode_snake(state)
    return StateSample(
        dist_field=gridmod.bfs_field(board, target),
        uid=f"snake:{size}:{seed}:{state.steps}", game="snake",
        split=split_for_seed(seed), size=size, topology="snake",
        board=board, focus=focus, target=target,
        header=sk.render_header(state), ascii_board=sk.render_ascii(state),
        questions=questions)


@dataclass
class SamplerConfig:
    maze_sizes: Sequence[int] = (7, 9, 11, 15, 21, 25, 31)
    maze_topologies: Sequence[str] = ("corridor", "tree", "loops", "random_obstacle")
    snake_sizes: Sequence[int] = (8, 10, 12, 14, 16)
    snake_fraction: float = 0.45
    augment: bool = True
    seed_space: int = 1_000_000


class TaskSampler:
    """Endless stream of :class:`StateSample` restricted to one split."""

    def __init__(self, cfg: SamplerConfig, split: str, seed: int = 0):
        self.cfg = cfg
        self.split = split
        self.rng = random.Random(seed)

    def _draw_seed(self) -> int:
        while True:
            seed = self.rng.randrange(self.cfg.seed_space)
            if split_for_seed(seed) == self.split:
                return seed

    def __iter__(self) -> Iterator[StateSample]:
        while True:
            sample = self.sample()
            if sample is not None:
                yield sample

    def sample(self) -> Optional[StateSample]:
        seed = self._draw_seed()
        if self.rng.random() < self.cfg.snake_fraction:
            size = self.rng.choice(list(self.cfg.snake_sizes))
            return sample_snake_state(seed, size, self.rng, self.cfg.augment)
        size = self.rng.choice(list(self.cfg.maze_sizes))
        topology = self.rng.choice(list(self.cfg.maze_topologies))
        return sample_maze_state(seed, size, topology, self.rng, self.cfg.augment)

    def batch(self, states: int) -> list[StateSample]:
        out: list[StateSample] = []
        while len(out) < states:
            sample = self.sample()
            if sample is not None:
                out.append(sample)
        return out


# --------------------------------------------------------------------------
# Collation
# --------------------------------------------------------------------------

def collate(states: Sequence[StateSample], tokenizer, *, max_prefix: int = 320,
            max_candidate: int = 48, text_only: bool = False,
            device: str | torch.device = "cpu") -> dict:
    """Turn states into the tensor batch :meth:`JevonModel.forward` expects."""
    prefixes: list[list[int]] = []
    candidates: list[list[list[int]]] = []
    anchors: list[list[tuple[int, int]]] = []
    targets: list[list[float]] = []
    types: list[int] = []
    state_index: list[int] = []
    focus: list[tuple[int, int]] = []
    target_cell: list[tuple[int, int]] = []
    meta: list[dict] = []

    for s_idx, state in enumerate(states):
        context = state.ascii_board if text_only else state.header
        for question in state.questions:
            prefix = tokenizer.encode(
                f"{context}\n{question.qtype}\n{question.instructions}",
                add_bos=True, add_eos=True)[:max_prefix]
            prefixes.append(prefix)
            candidates.append([
                tokenizer.encode(text, add_bos=True, add_eos=True)[:max_candidate]
                for text in question.candidate_texts])
            anchors.append([a if a is not None else (-1, -1) for a in question.anchors])
            targets.append(list(question.probs))
            types.append(TYPE_INDEX[question.qtype])
            state_index.append(s_idx)
            focus.append(state.focus)
            target_cell.append(state.target)
            meta.append({"uid": state.uid, "game": state.game, "size": state.size,
                         "topology": state.topology, "question": question.name,
                         "type": question.qtype, "candidate_ids": question.candidate_ids,
                         "probs": list(question.probs)})

    q = len(prefixes)
    lp = max(len(p) for p in prefixes)
    kmax = max(max(len(c) for c in candidates), max(len(t) for t in targets))
    lc = max(max(len(ids) for ids in group) for group in candidates)

    prefix_ids = torch.zeros(q, lp, dtype=torch.long)
    cand_ids = torch.zeros(q, kmax, lc, dtype=torch.long)
    cand_valid = torch.zeros(q, kmax, dtype=torch.bool)
    target_probs = torch.zeros(q, kmax)
    anchor_t = torch.full((q, kmax, 2), -1, dtype=torch.long)

    for i in range(q):
        prefix_ids[i, : len(prefixes[i])] = torch.tensor(prefixes[i])
        for k, ids in enumerate(candidates[i]):
            cand_ids[i, k, : len(ids)] = torch.tensor(ids)
            anchor_t[i, k] = torch.tensor(anchors[i][k])
        # A Boolean has one candidate path but a two-way distribution.
        cand_valid[i, : len(targets[i])] = True
        target_probs[i, : len(targets[i])] = torch.tensor(targets[i])

    batch = {
        "prefix_ids": prefix_ids,
        "candidate_ids": cand_ids,
        "candidate_valid": cand_valid,
        "target_probs": target_probs,
        "anchors": anchor_t,
        "question_type": torch.tensor(types, dtype=torch.long),
        "question_state": torch.tensor(state_index, dtype=torch.long),
        "focus": torch.tensor(focus, dtype=torch.long),
        "target": torch.tensor(target_cell, dtype=torch.long),
    }
    if not text_only:
        boards, passable, sizes = gridmod.pad_boards([s.board for s in states])
        batch.update(boards=boards, passable=passable, board_size=sizes)
        if all(s.dist_field is not None for s in states):
            batch["dist_field"] = gridmod.pad_fields([s.dist_field for s in states])
    batch = {k: v.to(device) for k, v in batch.items()}
    batch["meta"] = meta
    return batch


def build_corpus(sampler: TaskSampler, states: int = 400) -> list[str]:
    """Text used to fit the tokenizer vocabulary."""
    corpus: list[str] = []
    for state in sampler.batch(states):
        corpus.append(state.header)
        for question in state.questions:
            corpus.append(question.instructions)
            corpus.extend(question.candidate_texts)
    corpus.extend(_PREFIXES)
    corpus.extend(_SUFFIXES)
    return corpus


def freeze_split(path: str | Path, cfg: SamplerConfig, split: str, states: int,
                 seed: int) -> int:
    """Write a fixed evaluation set so numbers stay comparable across runs."""
    sampler = TaskSampler(cfg, split, seed)
    rows = []
    for state in sampler.batch(states):
        rows.append({
            "uid": state.uid, "game": state.game, "split": state.split,
            "size": state.size, "topology": state.topology,
            "header": state.header, "focus": list(state.focus),
            "target": list(state.target),
            "board": state.board.to(torch.int16).flatten().tolist()
            if state.game == "maze" else state.board.flatten().tolist(),
            "shape": list(state.board.shape),
            "dist_field": state.dist_field.flatten().tolist(),
            "questions": [{
                "name": q.name, "type": q.qtype, "instructions": q.instructions,
                "candidate_ids": q.candidate_ids, "candidate_texts": q.candidate_texts,
                "anchors": [list(a) if a else None for a in q.anchors],
                "probs": q.probs} for q in state.questions],
        })
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("".join(json.dumps(r) + "\n" for r in rows))
    return len(rows)


def load_frozen(path: str | Path) -> list[StateSample]:
    out = []
    for line in Path(path).read_text().splitlines():
        row = json.loads(line)
        board = torch.tensor(row["board"], dtype=torch.float32).view(*row["shape"])
        questions = [QuestionSample(
            q["name"], q["type"], q["instructions"], q["candidate_ids"],
            q["candidate_texts"],
            [tuple(a) if a else None for a in q["anchors"]], q["probs"])
            for q in row["questions"]]
        shape = row["shape"][1:]
        field_t = (torch.tensor(row["dist_field"], dtype=torch.float32).view(*shape)
                   if "dist_field" in row else gridmod.bfs_field(board, tuple(row["target"])))
        out.append(StateSample(
            row["uid"], row["game"], row["split"], row["size"], row["topology"],
            board, tuple(row["focus"]), tuple(row["target"]), row["header"], "",
            questions, dist_field=field_t))
    return out
