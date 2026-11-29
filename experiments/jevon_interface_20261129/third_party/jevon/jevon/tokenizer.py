"""A compact word-level tokenizer with byte fallback.

Jevon-S is trained from scratch, so a 150k-entry subword vocabulary would put
most of the parameter budget in an embedding table that the task never
exercises.  This tokenizer keeps the vocabulary in the low thousands: words seen
during corpus construction become single ids, and anything unseen decomposes
into bytes, so no input is ever rejected.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence

PAD, UNK, BOS, EOS, SEP = "<pad>", "<unk>", "<bos>", "<eos>", "<sep>"
SPECIALS: tuple[str, ...] = (PAD, UNK, BOS, EOS, SEP)

# Words, signed integers, and single non-space symbols. Coordinates such as
# "(12,7)" split into "(", "12", ",", "7", ")" so numbers stay atomic.
_PATTERN = re.compile(r"[A-Za-z]+|\d+|[^\sA-Za-z\d]")


class JevonTokenizer:
    def __init__(self, vocab: Sequence[str]):
        self.itos = list(vocab)
        self.stoi = {tok: i for i, tok in enumerate(self.itos)}
        for special in SPECIALS:
            if special not in self.stoi:
                raise ValueError(f"vocabulary is missing {special!r}")
        self.pad_id = self.stoi[PAD]
        self.unk_id = self.stoi[UNK]
        self.bos_id = self.stoi[BOS]
        self.eos_id = self.stoi[EOS]
        self.sep_id = self.stoi[SEP]
        self._byte_base = self.stoi.get("<byte_0>")

    def __len__(self) -> int:
        return len(self.itos)

    @classmethod
    def build(cls, corpus: Iterable[str], max_vocab: int = 4096,
              min_count: int = 2) -> "JevonTokenizer":
        counts: Counter[str] = Counter()
        for text in corpus:
            counts.update(_PATTERN.findall(text.lower()))
        vocab = list(SPECIALS)
        vocab += [f"<byte_{i}>" for i in range(256)]     # always-available fallback
        room = max_vocab - len(vocab)
        seen = set(vocab)
        for token, count in counts.most_common():
            if room <= 0:
                break
            if count < min_count or token in seen:
                continue
            vocab.append(token)
            seen.add(token)
            room -= 1
        return cls(vocab)

    def encode(self, text: str, *, add_bos: bool = False,
               add_eos: bool = False) -> list[int]:
        ids: list[int] = [self.bos_id] if add_bos else []
        for token in _PATTERN.findall(text.lower()):
            index = self.stoi.get(token)
            if index is not None:
                ids.append(index)
            elif self._byte_base is not None:
                ids.extend(self._byte_base + b for b in token.encode("utf-8"))
            else:
                ids.append(self.unk_id)
        if add_eos:
            ids.append(self.eos_id)
        return ids

    def decode(self, ids: Sequence[int]) -> str:
        out, pending = [], bytearray()

        def flush() -> None:
            if pending:
                out.append(pending.decode("utf-8", errors="replace"))
                pending.clear()

        for index in ids:
            token = self.itos[index] if 0 <= index < len(self.itos) else UNK
            if token.startswith("<byte_") and token.endswith(">"):
                pending.append(int(token[6:-1]))
                continue
            flush()
            if token not in SPECIALS:
                out.append(token)
        flush()
        return " ".join(out)

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps({"vocab": self.itos}, ensure_ascii=False))

    @classmethod
    def load(cls, path: str | Path) -> "JevonTokenizer":
        return cls(json.loads(Path(path).read_text())["vocab"])
