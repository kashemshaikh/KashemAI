# CPU/GPU পরিকল্পনা

## CPU phase
- 4–16 core development machine: tokenizer build, preprocessing, tests, 0.5M–10M prototype experiments.
- RAM 16–64 GB সুবিধাজনক; SSD-তে dataset/checkpoint রাখুন।
- CPU smoke run-কে quality proof ভাববেন না।

## Single GPU phase
- VRAM 24–48 GB class hardware দিয়ে ছোট/মাঝারি model experimentation; exact fit depends on sequence length, batch, optimizer states.
- BF16/FP16 only when hardware supports; gradient accumulation and checkpointing.
- profile tokens/sec, peak VRAM, validation loss, data throughput.

## Multi-GPU phase
- NCCL-compatible interconnect, high-throughput storage, reliable checkpointing.
- DDP first; then FSDP/ZeRO or tensor/pipeline parallel only when model size requires.
- monitor data duplication, gradient synchronization, failure recovery and determinism.

## Go/no-go gates
1. Data license/provenance audit complete.
2. Tokenizer quality benchmark passes.
3. Training loss decreases on train and validation behaves plausibly.
4. Checkpoint resume reproduces expected step.
5. Bengali held-out benchmark improves without regressions.
6. Safety, privacy and contamination tests pass.

Large-budget procurement requires independent power, cooling, network, staffing, utilization and total-cost-of-ownership study. Do not purchase a cluster from parameter-count estimates alone.
