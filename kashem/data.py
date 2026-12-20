from __future__ import annotations

import hashlib
import json
import os
import tempfile
import unicodedata
from pathlib import Path
from typing import Iterable, Iterator

import torch
from torch.utils.data import Dataset

from .tokenizer import ByteBPETokenizer


def extract_text_record(obj) -> str | None:
    if isinstance(obj, str):
        return obj
    if not isinstance(obj, dict):
        return None
    if isinstance(obj.get("text"), str):
        return obj["text"]
    messages = obj.get("messages")
    if isinstance(messages, list):
        parts = []
        for message in messages:
            if isinstance(message, dict) and isinstance(message.get("content"), str):
                parts.append(message["content"])
        return "\n".join(parts) if parts else None
    return None


def iter_text_records(path: str | Path) -> Iterator[str]:
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(p)
    if p.suffix.lower() in {".jsonl", ".ndjson"}:
        with p.open("r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                if not line.strip():
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid JSONL at {p}:{line_no}: {exc}") from exc
                text = extract_text_record(obj)
                if text:
                    yield text
    else:
        # Keep paragraph boundaries while avoiding one giant string in memory.
        with p.open("r", encoding="utf-8", errors="replace") as f:
            current: list[str] = []
            for line in f:
                if line.strip():
                    current.append(line.rstrip())
                elif current:
                    yield "\n".join(current)
                    current = []
            if current:
                yield "\n".join(current)


def prepare_corpus(inputs: Iterable[str | Path], output: str | Path,
                   min_chars: int = 20, max_chars: int = 200_000) -> dict:
    """Normalize and deduplicate records without ever overwriting an input.

    Output is written to a temporary file in the destination directory and
    atomically replaced only after every source has been read successfully.
    """
    if min_chars < 0 or max_chars < min_chars:
        raise ValueError("require 0 <= min_chars <= max_chars")

    sources = [Path(source).expanduser() for source in inputs]
    out = Path(output).expanduser()
    out.parent.mkdir(parents=True, exist_ok=True)

    resolved_out = out.resolve()
    for source in sources:
        resolved_source = source.resolve()
        same_file = resolved_source == resolved_out
        if not same_file and source.exists() and out.exists():
            try:
                same_file = os.path.samefile(source, out)
            except OSError:
                same_file = False
        if same_file:
            raise ValueError(f"output must not overwrite an input source: {source}")

    seen: set[str] = set()
    total = written = duplicates = rejected = 0
    fd, temp_name = tempfile.mkstemp(prefix=f".{out.name}.", suffix=".tmp", dir=out.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as dst:
            for source in sources:
                for text in iter_text_records(source):
                    total += 1
                    text = unicodedata.normalize("NFC", text).replace("\x00", "").strip()
                    if len(text) < min_chars or len(text) > max_chars:
                        rejected += 1
                        continue
                    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
                    if digest in seen:
                        duplicates += 1
                        continue
                    seen.add(digest)
                    dst.write(text.replace("\r\n", "\n") + "\n\n")
                    written += 1
            dst.flush()
            os.fsync(dst.fileno())
        os.replace(temp_name, out)
    except Exception:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass
        raise

    return {"records_seen": total, "records_written": written,
            "duplicates": duplicates, "rejected_by_length": rejected,
            "output": str(out)}


class PretrainDataset(Dataset):
    """Non-overlapping next-token blocks from a prepared text corpus."""
    def __init__(self, path: str | Path, tokenizer: ByteBPETokenizer, seq_len: int):
        tokens: list[int] = []
        for text in iter_text_records(path):
            tokens.extend(tokenizer.encode(text))
            tokens.append(tokenizer.special_to_id["<|end|>"])
        self.tokens = torch.tensor(tokens, dtype=torch.long)
        self.seq_len = seq_len
        self.blocks = max(0, (len(self.tokens) - 1) // seq_len)
        if self.blocks == 0:
            raise ValueError("corpus is too small for one training block")

    def __len__(self) -> int:
        return self.blocks

    def __getitem__(self, idx: int):
        start = idx * self.seq_len
        block = self.tokens[start:start + self.seq_len + 1]
        x = block[:-1]
        y = block[1:].clone()
        if x.numel() != self.seq_len:
            raise IndexError(idx)
        return x, y


class SFTDataset(Dataset):
    """Instruction/chat dataset; loss is applied only to assistant messages."""
    def __init__(self, path: str | Path, tokenizer: ByteBPETokenizer, seq_len: int):
        self.examples: list[tuple[torch.Tensor, torch.Tensor]] = []
        role_tokens = {"system": "<|system|>", "user": "<|user|>",
                       "assistant": "<|assistant|>", "tool": "<|tool|>"}
        end_id = tokenizer.special_to_id["<|end|>"]
        with Path(path).open("r", encoding="utf-8") as f:
            for line_no, line in enumerate(f, 1):
                if not line.strip():
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid SFT JSONL line {line_no}: {exc}") from exc
                messages = obj.get("messages") if isinstance(obj, dict) else None
                if not isinstance(messages, list):
                    raise ValueError(f"SFT line {line_no} must have a messages array")
                ids: list[int] = []
                predict: list[bool] = []
                for msg in messages:
                    if not isinstance(msg, dict) or msg.get("role") not in role_tokens:
                        continue
                    content = msg.get("content")
                    if not isinstance(content, str):
                        continue
                    ids.append(tokenizer.special_to_id[role_tokens[msg["role"]]])
                    predict.append(False)
                    body = tokenizer.encode(content)
                    ids.extend(body)
                    is_assistant = msg["role"] == "assistant"
                    predict.extend([is_assistant] * len(body))
                    ids.append(end_id)
                    predict.append(is_assistant)
                if len(ids) < 2:
                    continue
                # Break long dialogue streams into bounded chunks without padding.
                offset = 0
                while offset + 1 < len(ids):
                    chunk = ids[offset:offset + seq_len + 1]
                    mask = predict[offset:offset + seq_len + 1]
                    if len(chunk) < 2:
                        break
                    x = torch.tensor(chunk[:-1], dtype=torch.long)
                    y = torch.tensor([tok if flag else -100 for tok, flag in zip(chunk[1:], mask[1:])],
                                     dtype=torch.long)
                    if bool((y != -100).any()):
                        self.examples.append((x, y))
                    offset += seq_len
        if not self.examples:
            raise ValueError("no assistant response tokens found in SFT dataset")

    def __len__(self):
        return len(self.examples)

    def __getitem__(self, idx):
        return self.examples[idx]
