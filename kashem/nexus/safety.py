from __future__ import annotations
import re
from dataclasses import dataclass

@dataclass
class SafetyResult:
    allowed: bool
    reason: str = ""
    redacted_text: str = ""

_SECRET_PATTERNS = [
    (re.compile(r"(?i)(api[_-]?key|password|secret|token)\s*[:=]\s*[^\s,;]+"), r"\1=[REDACTED]"),
    (re.compile(r"\b\d{13,19}\b"), "[REDACTED_NUMBER]"),
]

def redact(text: str) -> str:
    out = text
    for pattern, replacement in _SECRET_PATTERNS:
        out = pattern.sub(replacement, out)
    return out

def inspect_input(text: str, max_chars: int = 20000) -> SafetyResult:
    if not isinstance(text, str) or not text.strip():
        return SafetyResult(False, "empty_input", "")
    if len(text) > max_chars:
        return SafetyResult(False, "input_too_large", "")
    return SafetyResult(True, "", redact(text))

def safe_path(root: str, candidate: str):
    from pathlib import Path
    base = Path(root).resolve()
    target = (base / candidate).resolve()
    if target != base and base not in target.parents:
        raise ValueError("path escapes allowed workspace")
    return target
