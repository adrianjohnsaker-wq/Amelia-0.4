"""Retrieve the pinned public Jevon checkpoint with a mandatory SHA-256 check."""

import hashlib
import os
import tempfile
import urllib.request
from pathlib import Path

URL = ("https://huggingface.co/lewislululu/jevon/resolve/"
       "97f78c9afc6fc949f5714d5ede85c6c66bf911ff/runs/jevon-final/balanced.pt?download=true")
EXPECTED = "42940a69544849f3e846f3e2119e3b01e769ba10ee1e21e68cd69203cfa4d64f"
DEST = Path(__file__).resolve().parent / "third_party/jevon/runs/jevon-final/balanced.pt"


def main():
    if DEST.exists():
        raise FileExistsError("checkpoint already exists; refusing to replace it")
    DEST.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".jevon-", dir=DEST.parent)
    try:
        h = hashlib.sha256()
        with os.fdopen(fd, "wb") as out, urllib.request.urlopen(URL, timeout=90) as source:
            for block in iter(lambda: source.read(1024 * 1024), b""):
                h.update(block)
                out.write(block)
            out.flush()
            os.fsync(out.fileno())
        if h.hexdigest() != EXPECTED:
            raise ValueError("download does not match the pinned checkpoint digest")
        os.link(tmp, DEST)
        print(f"Verified Jevon weights: {DEST}")
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


if __name__ == "__main__":
    main()
