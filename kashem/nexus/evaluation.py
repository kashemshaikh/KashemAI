from __future__ import annotations
import math

def perplexity(mean_loss:float)->float:
    if mean_loss<0: raise ValueError("loss must be non-negative")
    return math.exp(min(mean_loss,80.0))

def evaluate_text(text:str,required_terms=()):
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    checks={"nonempty":bool(text.strip()),"has_replacement_char":"\ufffd" not in text,"required_terms":all(t.casefold() in text.casefold() for t in required_terms)}
    return {"checks":checks,"passed":all(checks.values()),"warning":"Heuristic checks are not a measure of intelligence or factual truth."}
