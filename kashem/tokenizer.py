"""A small byte-level BPE tokenizer trained from supplied text, with byte fallback.

This is a deliberately transparent research implementation, not a high-throughput
production tokenizer. Every UTF-8 byte is always representable, including Bengali.
"""
from __future__ import annotations

import json
import re
import hashlib
from collections import Counter
from pathlib import Path
from typing import Iterable


SPECIAL_TOKENS = ["<|pad|>", "<|bos|>", "<|end|>", "<|system|>", "<|user|>", "<|assistant|>", "<|tool|>"]


def _replace_pair(seq: list[int], pair: tuple[int, int], new_id: int) -> list[int]:
    out: list[int] = []
    i = 0
    while i < len(seq):
        if i + 1 < len(seq) and (seq[i], seq[i + 1]) == pair:
            out.append(new_id)
            i += 2
        else:
            out.append(seq[i])
            i += 1
    return out


class ByteBPETokenizer:
    def __init__(self, merges: list[tuple[int, int]] | None = None):
        self.merges = list(merges or [])
        self.token_bytes: list[bytes] = [bytes([i]) for i in range(256)]
        for left, right in self.merges:
            if left >= len(self.token_bytes) or right >= len(self.token_bytes):
                raise ValueError("invalid merge table: merge references an unknown token")
            self.token_bytes.append(self.token_bytes[left] + self.token_bytes[right])
        self.special_to_id = {token: 256 + len(self.merges) + i for i, token in enumerate(SPECIAL_TOKENS)}
        self.id_to_special = {v: k for k, v in self.special_to_id.items()}
        self._special_pattern = re.compile("(" + "|".join(re.escape(x) for x in SPECIAL_TOKENS) + ")")
        self.trained = bool(self.merges)

    @property
    def vocab_size(self) -> int:
        return 256 + len(self.merges) + len(SPECIAL_TOKENS)

    @classmethod
    def train(cls, texts: Iterable[str], vocab_size: int = 2048, min_frequency: int = 2,
              max_train_bytes: int = 50_000_000) -> "ByteBPETokenizer":
        max_merges = max(0, vocab_size - 256 - len(SPECIAL_TOKENS))
        sequences: list[list[int]] = []
        used = 0
        for text in texts:
            raw = text.encode("utf-8", errors="replace")
            if not raw:
                continue
            if used >= max_train_bytes:
                break
            raw = raw[: max_train_bytes - used]
            used += len(raw)
            sequences.append(list(raw))
        if not sequences:
            raise ValueError("no training text found; provide a non-empty UTF-8 corpus")
        merges: list[tuple[int, int]] = []
        for _ in range(max_merges):
            counts: Counter[tuple[int, int]] = Counter()
            for seq in sequences:
                counts.update(zip(seq, seq[1:]))
            if not counts:
                break
            pair, frequency = counts.most_common(1)[0]
            if frequency < min_frequency:
                break
            new_id = 256 + len(merges)
            sequences = [_replace_pair(seq, pair, new_id) for seq in sequences]
            merges.append(pair)
        tok = cls(merges)
        tok.trained = True
        return tok

    def _encode_bytes(self, raw: bytes) -> list[int]:
        seq = list(raw)
        for rank, pair in enumerate(self.merges):
            seq = _replace_pair(seq, pair, 256 + rank)
            if len(seq) <= 1:
                break
        return seq

    def encode(self, text: str, add_bos: bool = False, add_end: bool = False,
               allow_special_tokens: bool = False) -> list[int]:
        """Encode text, treating special-token spellings as ordinary text by default.

        Set ``allow_special_tokens=True`` only for trusted, programmatically
        constructed message templates. User-provided content should use the
        default so text such as ``<|assistant|>`` cannot forge message boundaries.
        """
        if not isinstance(text, str):
            raise TypeError("text must be a string")
        ids: list[int] = [self.special_to_id["<|bos|>"]] if add_bos else []
        if allow_special_tokens:
            pieces = self._special_pattern.split(text)
            for part in pieces:
                if not part:
                    continue
                special_id = self.special_to_id.get(part)
                if special_id is not None:
                    ids.append(special_id)
                else:
                    ids.extend(self._encode_bytes(part.encode("utf-8", errors="replace")))
        else:
            ids.extend(self._encode_bytes(text.encode("utf-8", errors="replace")))
        if add_end:
            ids.append(self.special_to_id["<|end|>"])
        return ids

    def decode(self, ids: Iterable[int], skip_special_tokens: bool = True) -> str:
        chunks: list[bytes] = []
        for token_id in ids:
            token_id = int(token_id)
            if token_id in self.id_to_special:
                if not skip_special_tokens:
                    chunks.append(self.id_to_special[token_id].encode("utf-8"))
                continue
            if 0 <= token_id < len(self.token_bytes):
                chunks.append(self.token_bytes[token_id])
            else:
                raise ValueError(f"token id out of range: {token_id}")
        return b"".join(chunks).decode("utf-8", errors="replace")

    def fingerprint(self) -> str:
        canonical = json.dumps({"format": "kashem-byte-bpe-v1", "merges": [list(p) for p in self.merges],
                                "special_tokens": SPECIAL_TOKENS}, ensure_ascii=False,
                               sort_keys=True, separators=(",", ":")).encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()

    def save(self, path: str | Path) -> None:
        obj = {"format": "kashem-byte-bpe-v1", "merges": [list(p) for p in self.merges],
               "special_tokens": SPECIAL_TOKENS}
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "ByteBPETokenizer":
        obj = json.loads(Path(path).read_text(encoding="utf-8"))
        if obj.get("format") != "kashem-byte-bpe-v1":
            raise ValueError("unsupported tokenizer format")
        if obj.get("special_tokens") != SPECIAL_TOKENS:
            raise ValueError("special-token layout mismatch")
        return cls([tuple(map(int, p)) for p in obj["merges"]])
