from __future__ import annotations

import argparse
from dataclasses import replace
from pathlib import Path
import hashlib
import json
from importlib import resources

from .checkpoint import load_checkpoint
from .config import ModelConfig
from .data import PretrainDataset, SFTDataset, prepare_corpus, iter_text_records
from .model import KashemLM
from .tokenizer import ByteBPETokenizer
from .training import estimate_parameters, run_training, seed_everything, evaluate_loss


def _file_sha256(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def prepare_main(argv=None):
    p = argparse.ArgumentParser(description="Normalize and deduplicate text/JSONL files")
    p.add_argument("inputs", nargs="+", help=".txt or .jsonl input files")
    p.add_argument("--output", default="datasets/processed/train.txt")
    args = p.parse_args(argv)
    print(prepare_corpus(args.inputs, args.output))


def tokenizer_main(argv=None):
    p = argparse.ArgumentParser(description="Train KashemAI's byte-level BPE tokenizer")
    p.add_argument("--input", required=True)
    p.add_argument("--output", default="artifacts/tokenizer/kashem_bpe.json")
    p.add_argument("--vocab-size", type=int, default=1024)
    p.add_argument("--max-train-bytes", type=int, default=1_000_000,
                   help="CPU-friendly sample cap; raise only after profiling")
    p.add_argument("--min-frequency", type=int, default=2)
    args = p.parse_args(argv)
    tok = ByteBPETokenizer.train(iter_text_records(args.input),
                                 vocab_size=args.vocab_size,
                                 min_frequency=args.min_frequency,
                                 max_train_bytes=args.max_train_bytes)
    tok.save(args.output)
    print(f"Saved tokenizer: {args.output} | vocab_size={tok.vocab_size} | merges={len(tok.merges)}")


def pretrain_main(argv=None):
    p = argparse.ArgumentParser(description="Pretrain KashemLM from random initialization")
    p.add_argument("--input", required=True)
    p.add_argument("--tokenizer", default="artifacts/tokenizer/kashem_bpe.json")
    p.add_argument("--config", default=None,
                   help="model config JSON (default: packaged configs/cpu_seed.json)")
    p.add_argument("--output", default="artifacts/checkpoints/pretrain")
    p.add_argument("--steps", type=int, default=1000)
    p.add_argument("--batch-size", type=int, default=4)
    p.add_argument("--lr", type=float, default=3e-4)
    p.add_argument("--device", default="cpu")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--init-checkpoint", default=None,
                   help="continue pretraining from a KashemAI checkpoint; no external weights")
    args = p.parse_args(argv)
    tok = ByteBPETokenizer.load(args.tokenizer)
    if args.config:
        cfg = ModelConfig.from_json(args.config)
    else:
        packaged_config = resources.files("kashem").joinpath("configs/cpu_seed.json")
        cfg = ModelConfig(**json.loads(packaged_config.read_text(encoding="utf-8")))
        cfg.validate()
    cfg = replace(cfg, vocab_size=tok.vocab_size)
    cfg.validate()
    seed_everything(args.seed)
    start_step = 0
    if args.init_checkpoint:
        model, previous = load_checkpoint(args.init_checkpoint, device=args.device)
        if model.config.as_dict() != cfg.as_dict():
            raise ValueError("initial checkpoint architecture does not match requested config")
        old_hash = (previous.get("extra") or {}).get("tokenizer_sha256")
        if old_hash and old_hash != tok.fingerprint():
            raise ValueError("initial checkpoint was trained with a different tokenizer")
        start_step = int(previous["step"])
        print(f"Continuing from KashemAI checkpoint step={start_step}; optimizer state restarts")
    else:
        model = KashemLM(cfg)
    dataset = PretrainDataset(args.input, tok, cfg.max_seq_len)
    print(f"KashemLM parameters: {estimate_parameters(model):,}")
    print(f"Training blocks: {len(dataset):,} | device={args.device}")
    run_training(model, dataset, args.output, steps=args.steps, batch_size=args.batch_size,
                 learning_rate=args.lr, device=args.device, seed=args.seed,
                 step_offset=start_step,
                 checkpoint_metadata={"tokenizer_sha256": tok.fingerprint(),
                                      "dataset_sha256": _file_sha256(args.input),
                                      "training_stage": "pretraining"})


def sft_main(argv=None):
    p = argparse.ArgumentParser(description="Supervised fine-tuning on your own conversation JSONL")
    p.add_argument("--input", required=True)
    p.add_argument("--tokenizer", default="artifacts/tokenizer/kashem_bpe.json")
    p.add_argument("--checkpoint", default="artifacts/checkpoints/pretrain/latest.pt")
    p.add_argument("--output", default="artifacts/checkpoints/sft")
    p.add_argument("--steps", type=int, default=500)
    p.add_argument("--batch-size", type=int, default=4)
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--device", default="cpu")
    args = p.parse_args(argv)
    tok = ByteBPETokenizer.load(args.tokenizer)
    model, payload = load_checkpoint(args.checkpoint, device=args.device)
    if model.config.vocab_size != tok.vocab_size:
        raise ValueError("checkpoint/tokenizer vocabulary mismatch")
    checkpoint_tokenizer_hash = (payload.get("extra") or {}).get("tokenizer_sha256")
    if checkpoint_tokenizer_hash and checkpoint_tokenizer_hash != tok.fingerprint():
        raise ValueError("checkpoint was trained with a different tokenizer")
    dataset = SFTDataset(args.input, tok, model.config.max_seq_len)
    print(f"SFT examples: {len(dataset):,} | starting from step={payload['step']}")
    run_training(model, dataset, args.output, steps=args.steps, batch_size=args.batch_size,
                 learning_rate=args.lr, device=args.device,
                 checkpoint_metadata={"tokenizer_sha256": tok.fingerprint(),
                                      "dataset_sha256": _file_sha256(args.input),
                                      "training_stage": "supervised_finetuning"})


def evaluate_main(argv=None):
    p = argparse.ArgumentParser(description="Evaluate next-token loss on a held-out text corpus")
    p.add_argument("--input", required=True)
    p.add_argument("--checkpoint", default="artifacts/checkpoints/pretrain/latest.pt")
    p.add_argument("--tokenizer", default="artifacts/tokenizer/kashem_bpe.json")
    p.add_argument("--device", default="cpu")
    p.add_argument("--batch-size", type=int, default=4)
    args = p.parse_args(argv)
    tok = ByteBPETokenizer.load(args.tokenizer)
    model, payload = load_checkpoint(args.checkpoint, device=args.device)
    if model.config.vocab_size != tok.vocab_size:
        raise ValueError("checkpoint/tokenizer vocabulary mismatch")
    expected = (payload.get("extra") or {}).get("tokenizer_sha256")
    if expected and expected != tok.fingerprint():
        raise ValueError("checkpoint was trained with a different tokenizer")
    dataset = PretrainDataset(args.input, tok, model.config.max_seq_len)
    loss = evaluate_loss(model, dataset, batch_size=args.batch_size, device=args.device)
    import math
    ppl = math.exp(loss) if loss < 80 else float("inf")
    print(f"validation_loss={loss:.4f} perplexity={ppl:.2f}")


def chat_main(argv=None):
    p = argparse.ArgumentParser(description="Talk to a locally trained KashemAI checkpoint")
    p.add_argument("--checkpoint", default="artifacts/checkpoints/sft/latest.pt")
    p.add_argument("--tokenizer", default="artifacts/tokenizer/kashem_bpe.json")
    p.add_argument("--device", default="cpu")
    args = p.parse_args(argv)
    from .chat import ChatEngine
    model, payload = load_checkpoint(args.checkpoint, device=args.device)
    tok = ByteBPETokenizer.load(args.tokenizer)
    expected = (payload.get("extra") or {}).get("tokenizer_sha256")
    if expected and expected != tok.fingerprint():
        raise ValueError("checkpoint was trained with a different tokenizer")
    engine = ChatEngine(model, tok, device=args.device)
    history = []
    print("KashemAI Genesis — /exit লিখে বন্ধ করুন।")
    while True:
        try:
            text = input("আপনি: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if text.lower() in {"/exit", "/quit"}:
            break
        if not text:
            continue
        answer = engine.reply(history, text)
        print(f"KashemAI: {answer}\n")
        history.extend([{"role": "user", "content": text}, {"role": "assistant", "content": answer}])


def server_main(argv=None):
    p = argparse.ArgumentParser(description="Run the localhost-only KashemAI chat UI")
    p.add_argument("--checkpoint", default="artifacts/checkpoints/sft/latest.pt")
    p.add_argument("--tokenizer", default="artifacts/tokenizer/kashem_bpe.json")
    p.add_argument("--device", default="cpu")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--db", default="artifacts/chat_history.sqlite3")
    args = p.parse_args(argv)
    from .server import serve
    serve(args.checkpoint, args.tokenizer, args.host, args.port, args.device, args.db)


def main():
    p = argparse.ArgumentParser(prog="kashem-ai")
    p.add_argument("command", choices=["prepare", "tokenizer", "pretrain", "sft", "evaluate", "chat", "server"])
    args, rest = p.parse_known_args()
    return {"prepare": prepare_main, "tokenizer": tokenizer_main,
            "pretrain": pretrain_main, "sft": sft_main, "evaluate": evaluate_main, "chat": chat_main,
            "server": server_main}[args.command](rest)

if __name__ == "__main__":
    main()
