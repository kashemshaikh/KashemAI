# পরিবর্তনের ইতিহাস

## 0.1.0 — Genesis baseline
- আগের Qwen-ভিত্তিক source tree থেকে সম্পূর্ণ আলাদা নতুন repository structure।
- Random initialization-সহ নিজস্ব decoder-only KashemLM implementation।
- Corpus-চালিত byte-level BPE tokenizer with UTF-8 byte fallback।
- Next-token pretraining এবং assistant-only SFT dataset/masking।
- CPU training loop, gradient clipping, checkpoint save/load ও tokenizer hash verification।
- CLI, terminal chat, localhost-only browser chat ও SQLite history।
- Optional user-triggered web search adapter; no AI inference API।
- CPU seed config, lab config, Bengali docs ও automated tests।

পরিচিত সীমা: production-scale data streaming/distributed training, preference optimization, high-end evaluation, KV cache, production security এবং full tool-agent orchestration এখনো নেই।

## 0.3.1 — Reliability and security hardening
- Corpus preparation এখন input file overwrite প্রত্যাখ্যান করে এবং atomic output replacement ব্যবহার করে।
- Tokenizer-এর default mode special-token spellings-কে সাধারণ text হিসেবে encode করে; trusted template parsing opt-in।
- Chat history থেকে system/tool role injection বাদ; user content literal encoding।
- Unicode replacement-character evaluation check সংশোধন।
- CSV/PDF/Research text join-এ প্রকৃত newline ব্যবহার।
- Adaptive assessment কেবল উপস্থিত ও finite training/validation loss তুলনা করে।
- Default model config Python package resource হিসেবে wheel-এ অন্তর্ভুক্ত।
- Non-loopback plugin API-তে শক্তিশালী bearer token বাধ্যতামূলক; request validation ও error disclosure সীমিত।
- Python snippet runner ডিফল্টে বন্ধ; explicit unsafe opt-in এবং POSIX best-effort resource caps যোগ।
- Windows chat launcher-এ project root directory নির্ধারণ।
- সংশ্লিষ্ট regression tests যোগ করা হয়েছে।
