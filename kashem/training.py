from __future__ import annotations

import random
from pathlib import Path

import torch
from torch.utils.data import DataLoader, Dataset

from .checkpoint import save_checkpoint
from .model import KashemLM


def _pad_collate(batch):
    """Pad variable-length SFT examples; padded targets are ignored by loss."""
    max_len = max(x.numel() for x, _ in batch)
    xs, ys = [], []
    for x, y in batch:
        pad = max_len - x.numel()
        if pad:
            x = torch.cat([x, torch.zeros(pad, dtype=x.dtype)])
            y = torch.cat([y, torch.full((pad,), -100, dtype=y.dtype)])
        xs.append(x)
        ys.append(y)
    return torch.stack(xs), torch.stack(ys)


def seed_everything(seed: int) -> None:
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def estimate_parameters(model: torch.nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def run_training(model: KashemLM, train_ds: Dataset, output: str | Path,
                 steps: int = 1000, batch_size: int = 8, learning_rate: float = 3e-4,
                 weight_decay: float = 0.1, grad_clip: float = 1.0,
                 device: str = "cpu", seed: int = 42, log_every: int = 10,
                 save_every: int = 500, workers: int = 0,
                 checkpoint_metadata: dict | None = None,
                 step_offset: int = 0) -> list[float]:
    if len(train_ds) <= 0:
        raise ValueError("training dataset is empty")
    seed_everything(seed)
    model.to(device)
    model.train()
    loader = DataLoader(train_ds, batch_size=batch_size, shuffle=True, drop_last=False,
                        num_workers=workers, collate_fn=_pad_collate)
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    losses: list[float] = []
    iterator = iter(loader)
    out = Path(output)
    for step in range(1, steps + 1):
        try:
            x, y = next(iterator)
        except StopIteration:
            iterator = iter(loader)
            x, y = next(iterator)
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad(set_to_none=True)
        _, loss = model(x, y)
        if loss is None or not torch.isfinite(loss):
            raise RuntimeError(f"non-finite training loss at step {step}: {loss}")
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), grad_clip)
        optimizer.step()
        value = float(loss.detach().cpu())
        losses.append(value)
        if log_every and (step == 1 or step % log_every == 0):
            print(f"step={step}/{steps} loss={value:.4f}")
        global_step = step_offset + step
        if save_every and global_step % save_every == 0:
            save_checkpoint(out / f"step_{global_step:08d}.pt", model, global_step, optimizer,
                            extra={**(checkpoint_metadata or {}), "training_loss": value})
    save_checkpoint(out / "latest.pt", model, step_offset + steps, optimizer,
                    extra={**(checkpoint_metadata or {}), "final_training_loss": losses[-1] if losses else None})
    return losses


@torch.no_grad()
def evaluate_loss(model: KashemLM, dataset: Dataset, batch_size: int = 8,
                  device: str = "cpu", max_batches: int = 100) -> float:
    model.to(device).eval()
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=False, collate_fn=_pad_collate)
    values = []
    for i, (x, y) in enumerate(loader):
        if i >= max_batches:
            break
        _, loss = model(x.to(device), y.to(device))
        if loss is not None:
            values.append(float(loss.cpu()))
    return sum(values) / max(1, len(values))
