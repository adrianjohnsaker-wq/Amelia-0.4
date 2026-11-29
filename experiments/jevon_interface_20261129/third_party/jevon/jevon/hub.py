"""Loading the published checkpoint from the HuggingFace Hub.

``JevonRunner`` takes a directory. On the Hub that directory arrives as a
snapshot download, so this module is the few lines in between -- kept in code
rather than in the README so the repo id has exactly one spelling, which a
test then pins the model card to.
"""
from __future__ import annotations

from pathlib import Path

import torch

from .inference import REPO_ID as _REPO_ID, JevonRunner

#: The published repository. One spelling, imported by anything that needs it.
REPO_ID = _REPO_ID

#: Where the checkpoint sits inside that repository.
#:
#: The Hub convention is weights at the root. This repo keeps the run
#: directory intact instead, because ``config.json``, ``tokenizer.json`` and
#: the ``.pt`` files are one artefact: a root-level copy of the config would
#: be a second spelling of the architecture, free to drift from the weights
#: sitting beside it, and this project has lost more time to writer/reader
#: pairs like that than to anything else.
CHECKPOINT = "runs/jevon-final"

#: What ``from_pretrained`` fetches when no checkpoint is named. Selected on
#: ``min(maze_action, snake_action)`` rather than on aggregate eval loss --
#: see "Which checkpoint ships" in the model card. Every published number
#: comes from this file.
DEFAULT_WEIGHTS = "balanced.pt"


def default_device() -> str:
    """The best device actually present, rather than the one this was built on.

    ``JevonRunner`` keeps ``mps`` as its default because every script in this
    repo runs on the machine the model was trained on. A download from the Hub
    is the opposite case -- most of them are CUDA or CPU -- and silently
    falling back from an unavailable ``mps`` would leave a CUDA user on CPU
    wondering why a 20M-parameter model is slow.
    """
    if torch.cuda.is_available():
        return "cuda"
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def from_pretrained(repo_id: str | Path = REPO_ID, *, device: str | None = None,
                    weights: str | None = None,
                    revision: str | None = None) -> JevonRunner:
    """A loaded ``JevonRunner``, from the Hub or from a local run directory.

    ``repo_id`` may be either. A path that already contains ``config.json`` is
    loaded straight from disk, so the same call works before and after
    publishing and in the tests, which have no network.

    Only the files needed to answer questions are fetched -- the config, the
    tokenizer and one checkpoint -- so this costs ~80MB rather than the whole
    repository. Name ``weights`` to pull a different one.
    """
    local = Path(repo_id)
    if (local / "config.json").is_file():
        return JevonRunner(local, device or default_device(), weights)

    try:
        from huggingface_hub import snapshot_download
    except ImportError as err:                   # optional: local runs need no Hub
        raise ImportError(
            "from_pretrained() needs huggingface_hub "
            "(`pip install huggingface_hub`). To load a run you already have, "
            "pass its directory instead: from_pretrained('runs/jevon-final')."
        ) from err

    # Named explicitly rather than left to resolve_weights' preference order:
    # the fallback scans a directory, and this one will only ever contain the
    # single file that was just downloaded.
    wanted = weights or DEFAULT_WEIGHTS
    snapshot = snapshot_download(
        str(repo_id), revision=revision,
        allow_patterns=[f"{CHECKPOINT}/config.json",
                        f"{CHECKPOINT}/tokenizer.json",
                        f"{CHECKPOINT}/{wanted}"])
    return JevonRunner(Path(snapshot) / CHECKPOINT,
                       device or default_device(), wanted)
