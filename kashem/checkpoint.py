from __future__ import annotations

from pathlib import Path
import torch

from .config import ModelConfig
from .model import KashemLM

FORMAT_VERSION = 1


def save_checkpoint(path: str | Path, model: KashemLM, step: int = 0,
                    optimizer=None, extra: dict | None = None) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "format_version": FORMAT_VERSION,
        "config": model.config.as_dict(),
        "model_state": model.state_dict(),
        "step": int(step),
        "extra": extra or {},
    }
    if optimizer is not None:
        payload["optimizer_state"] = optimizer.state_dict()
    tmp = p.with_suffix(p.suffix + ".tmp")
    torch.save(payload, tmp)
    tmp.replace(p)


def load_checkpoint(path: str | Path, device: str = "cpu", load_optimizer: bool = False):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"checkpoint not found: {p}")
    # weights_only prevents arbitrary Python object deserialization in current PyTorch.
    payload = torch.load(p, map_location=device, weights_only=True)
    if payload.get("format_version") != FORMAT_VERSION:
        raise ValueError("unsupported KashemAI checkpoint format")
    cfg = ModelConfig(**payload["config"])
    model = KashemLM(cfg).to(device)
    model.load_state_dict(payload["model_state"])
    model.eval()
    return model, payload
