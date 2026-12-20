# CPU/GPU পরিকল্পনা

## CPU development

- Python 3.11, PyTorch CPU build, 16–32 GB RAM, SSD; শুরুতে বিদ্যমান small config ব্যবহার।
- Unit tests, tokenizer/data cleaning, episodic memory, planner, workflow, plugin SDK, OCR/ASR/TTS backend contract এবং API পরীক্ষা CPU-তেই করা যাবে।
- Model config ছোট রাখুন; batch size 1–4, context 128–512 দিয়ে smoke test করুন।
- CPU int8 dynamic quantization কেবল supported Linear/RNN layer-এ কাজ করতে পারে; output parity ও latency মাপতে হবে।

## Single GPU development

- NVIDIA CUDA-compatible GPU; VRAM 12–24 GB হলে ছোট গবেষণা মডেল/sequence দিয়ে শুরু, mixed precision কেবল hardware ও implementation সমর্থন করলে চালু করুন।
- 24–48 GB VRAM-এ বড় batch/context বা বেশি parameter পরীক্ষা করা সম্ভব হতে পারে, কিন্তু প্রকৃত memory model size, optimizer, activation, sequence length ও batch-এর উপর নির্ভরশীল।
- `torchrun --nproc_per_node=N ...` দিয়ে multi-process DDP launch করুন; এই repo helper দেয়, পূর্ণ cluster scheduler নয়।

## Multi-GPU / cluster

- প্রতিটি node-এ একই code, tokenizer, dataset manifest ও checkpoint version pin করুন। NCCL (CUDA) বা Gloo (CPU) backend নির্বাচন করুন।
- Shared storage, network bandwidth, checkpoint atomicity, rank failure recovery, distributed sampler এবং experiment tracking production-grade করতে হবে।
- Start command প্রকল্পের training entrypoint ও DDP wrapper-এ integrate করে তারপর multi-node launch করুন; শুধু helper import করলেই distributed training হয় না।

## Memory estimate

শুধু weights-এর আনুমানিক হিসাব: `parameter_count × bytes_per_parameter`। FP32≈4 bytes, FP16/BF16≈2 bytes, INT8≈1 byte। Adam optimizer states, gradients, activations, KV cache, fragmentation ও framework overhead এতে নেই; বাস্তব VRAM/RAM বেশি লাগবে।

## Modality compute

Vision/video/ASR/TTS/OCR-এর নিজস্ব dataset ও model আলাদা প্রশিক্ষণ/benchmark চাই। এই সংস্করণে model architecture ও dataset recipe পূর্ণ নয়; আগে ছোট baseline, তারপর benchmark-ভিত্তিক scale-up করুন।
