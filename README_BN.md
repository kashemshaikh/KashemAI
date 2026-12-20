# KashemAI Nexus 0.3.1 — নিজস্ব ভাষা-মডেল গবেষণা ও capability foundation

**এই সংস্করণে কোনো Qwen, Llama, GPT, DeepSeek বা অন্য pretrained model, checkpoint, embedding বা tokenizer vocabulary ব্যবহার করা হয়নি।** মডেলের সব parameter `KashemLM`-এ random initialization থেকে শুরু হয়। Byte-level BPE tokenizer-ও আপনার সরবরাহ করা corpus থেকে শেখানো হয়।

এটি একটি গবেষণা-ভিত্তি ও runnable CPU micro-model scaffold—ChatGPT-সমমানের তৈরি assistant নয়। প্রথমে software/data/training pipeline যাচাই করুন, এরপর ধাপে ধাপে model size ও compute বাড়ান। `sample_corpus.txt` এবং `sample_instruction.jsonl` শুধু smoke test; এগুলো দিয়ে বুদ্ধিমান AI তৈরি হবে না।

## কী নিজের, আর কী dependency

নিজস্ব/এই repository-তে বাস্তবায়িত: tokenizer algorithm ও vocabulary training, Transformer blocks, RoPE, RMSNorm, SwiGLU, initialization, next-token training loop, assistant-only SFT masking, checkpoint format wrapper, prompt formatting, local chat server, data preparation ও test suite।

External pretrained brain ব্যবহার করা হয়নি। PyTorch কেবল tensor/autograd ও CPU/GPU গণনার library; এর কোনো pretrained weights ব্যবহার হয় না। Python standard library দিয়ে web server, SQLite ও optional DuckDuckGo HTML search করা হয়েছে। PyTorch-কে ভবিষ্যতে অন্য tensor backend দিয়ে প্রতিস্থাপন করা যাবে, তবে সেটি আলাদা engineering কাজ। Transformer ধারণাটি প্রতিষ্ঠিত গবেষণার ওপর ভিত্তি করে; এই repo নতুন বৈজ্ঞানিক architecture-এর দাবি করছে না।

## দ্রুত শুরু — Windows

Python 3.10–3.12 ব্যবহার করার পরামর্শ দেওয়া হচ্ছে। নতুন Python সংস্করণে PyTorch wheel না থাকলে supported Python ব্যবহার করুন।

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

## ধাপে ধাপে প্রথম CPU experiment

### ১) নিজের লেখা/অনুমতিপ্রাপ্ত corpus দিন

`datasets/raw/`-এ `.txt` বা `.jsonl` ফাইল রাখুন। sample corpus smoke test-এর জন্য মাত্র। বড় dataset-এ `prepare_corpus` পুরো normalized output memory-তে ধরে না, কিন্তু exact-deduplication index memory-তে রাখে—বিশাল corpus-এ পরে external-sort deduplication লাগবে।

```bash
python -m kashem.cli prepare datasets/raw/sample_corpus.txt --output datasets/processed/train.txt
```

### ২) নিজের tokenizer train করুন

```bash
python -m kashem.cli tokenizer --input datasets/processed/train.txt --output artifacts/tokenizer/kashem_bpe.json --vocab-size 512 --max-train-bytes 100000
```

এই Python BPE trainer শিক্ষামূলক ও CPU-friendly ছোট sample-এর জন্য। বড় web-scale corpus-এর জন্য এটিকে optimized C++/Rust trainer দিয়ে বদলাতে হবে। byte fallback-এর কারণে tokenizer বাংলা Unicode-ও encode করতে পারে; ভালো Bengali segmentation পেতে বড় ও বৈচিত্র্যময় বাংলা corpus দরকার।

### ৩) Random initialization থেকে pretrain করুন

```bash
python -m kashem.cli pretrain --input datasets/processed/train.txt --tokenizer artifacts/tokenizer/kashem_bpe.json --config configs/cpu_seed.json --steps 50 --batch-size 2 --device cpu
```

এটি `artifacts/checkpoints/pretrain/latest.pt`-এ checkpoint রাখবে। sample data-তে ৫০ step শুধু pipeline smoke-test; এর output অর্থপূর্ণ বাংলা assistant হবে না।

### ৪) নিজের instruction/conversation data দিয়ে SFT

`datasets/raw/sample_instruction.jsonl`-এর format দেখে নিজের `instruction.jsonl` তৈরি করুন। প্রত্যেক JSONL line-এ `messages` array, প্রতিটি message-এ `role` এবং `content` থাকবে। SFT loss শুধু assistant message-এর token-এ প্রয়োগ হয়।

```bash
python -m kashem.cli sft --input datasets/raw/sample_instruction.jsonl --tokenizer artifacts/tokenizer/kashem_bpe.json --checkpoint artifacts/checkpoints/pretrain/latest.pt --steps 50 --batch-size 2 --device cpu
```

SFT output `artifacts/checkpoints/sft/latest.pt` ফাইলে তৈরি হবে (output argument-টি folder path)। পরবর্তী corpus-এ pretraining চালিয়ে যেতে আগের KashemAI checkpoint দিন: `--init-checkpoint artifacts/checkpoints/pretrain/latest.pt`। এতে weights থাকবে, optimizer state নতুন করে শুরু হবে।

### ৫) Validation পরীক্ষা

আলাদা validation corpus তৈরি করে pretraining checkpoint-এর loss/perplexity মাপুন:

```bash
python -m kashem.cli evaluate --input datasets/processed/validation.txt --checkpoint artifacts/checkpoints/pretrain/latest.pt --tokenizer artifacts/tokenizer/kashem_bpe.json
```

একই tokenizer-এর hash checkpoint-এ রাখা হয়; ভুল tokenizer দিয়ে checkpoint load হতে দেওয়া হয় না।

### ৬) Local chat

Terminal:

```bash
python -m kashem.cli chat --checkpoint artifacts/checkpoints/sft/latest.pt --tokenizer artifacts/tokenizer/kashem_bpe.json --device cpu
```

Browser:

```bash
python -m kashem.cli server --checkpoint artifacts/checkpoints/sft/latest.pt --tokenizer artifacts/tokenizer/kashem_bpe.json --device cpu
```

তারপর `http://127.0.0.1:8765` খুলুন। server শুধু localhost-এ bind করে; internet/LAN-এ expose করবেন না। chat history SQLite-এ `artifacts/chat_history.sqlite3`-এ থাকে।

## Training stage

1. **Data foundation:** Bengali/English/অন্যান্য ভাষার permission-cleared corpus সংগ্রহ, deduplication, quality filtering, train/validation/test split, contamination checks।
2. **Tokenizer:** আপনার corpus-এ byte-level BPE train ও vocabulary স্থির করা। tokenizer বদলালে পুরনো model weights-এর সঙ্গে তা মেলানো যাবে না।
3. **Pretraining:** random weights থেকে next-token prediction। এখানেই ভাষা ও জ্ঞানভিত্তি শেখে; pretraining corpus-এর পরিমাণ ও মান খুব গুরুত্বপূর্ণ।
4. **Supervised fine-tuning:** বহু-ধাপের কথোপকথন, নির্দেশনা মেনে চলা, প্রশ্ন স্পষ্ট করা, tool-result ব্যবহার, অজানা বিষয় স্বীকার করা।
5. **Preference/safety training:** মানব মূল্যায়ন, preference pairs, red-team ও safety evaluation। এই repo-তে DPO/RLHF এখনো implement করা হয়নি।
6. **Tools/retrieval:** browser search, file search, calculator ইত্যাদি আলাদা permission-controlled tool; tool output হলো বাহ্যিক তথ্য, model weights নয়। বর্তমানে checkbox-এ user-triggered DuckDuckGo HTML search আছে; search engine markup বদলালে adapter update লাগতে পারে।
7. **Evaluation:** held-out Bengali benchmarks, factuality, hallucination, reasoning, instruction-following, latency, robustness, privacy ও safety। benchmark score ছাড়া “ChatGPT-এর মতো” দাবি করা যাবে না।

## CPU ও বাজেট সম্পর্কে বাস্তবতা

`configs/cpu_seed.json` ইচ্ছাকৃতভাবে ক্ষুদ্র। CPU-তে tokenizer/model code, ছোট corpus, data cleaning, unit test, debugging ও ছোট experiment করা যায়। 100M+ বা 1B+ model-কে বড় corpus-এ pretrain করতে CPU-only ব্যবস্থা বাস্তবসম্মত নয়—সময়, memory, throughput, বিদ্যুৎ ও cooling বাধা হবে। ১০,০০০ কোটি টাকার মতো বড় বাজেটের পরিকল্পনায় আগে স্বাধীন feasibility study, compute benchmark, data rights, energy/site, networking, storage, staffing, model evaluation ও staged procurement দরকার। টাকা থাকলেই ভালো model নিশ্চিত হয় না; সঠিক data, engineering, researchers এবং iterative measurement দরকার।

প্রাথমিক ধাপে বড় hardware কেনার আগে এই repository-র CPU smoke test এবং ছোট GPU pilot-এ throughput মাপুন। তারপর tokens/sec, GPU utilization, training loss curve, validation perplexity, checkpoint recovery, network/storage bottleneck ও প্রতি-billion-token cost পরিমাপ করে hardware scale নির্ধারণ করুন।

## Test

```bash
python -m pytest -q
```

## গুরুত্বপূর্ণ সীমা ও নিরাপত্তা

- Randomly initialized model প্রথমে কোনো ভাষা জানে না। tokenizer train করলেই AI জ্ঞান তৈরি হয় না; pretraining অপরিহার্য।
- Sampling উত্তরকে বৈচিত্র্যময় করে, কিন্তু অপ্রাসঙ্গিক random উত্তর তৈরি করা লক্ষ্য নয়। Instruction tuning ছাড়া model prompt মেনে চলবে না।
- Web search শুধু UI checkbox সক্রিয় করলে বর্তমান প্রশ্ন DuckDuckGo-তে পাঠায়; chat history বা private prompt পাঠায় না। Internet results untrusted; prompt injection ও ভুল তথ্যের ঝুঁকি থাকে।
- Search engine থেকে পাওয়া লেখা training corpus-এ যোগ করার আগে license/terms যাচাই করতে হবে।
- Checkpoint ফাইল trusted local output থেকে load করুন। PyTorch `weights_only=True` ব্যবহৃত হয়েছে; তবুও অপরিচিত checkpoint source বিশ্বাস করবেন না।
- এই initial chat server-এ authentication/TLS নেই; এটি কেবল localhost development-এর জন্য। LAN/Internet-এ expose করবেন না। Nexus plugin API-র জন্য আলাদা bearer-token security আছে।
- PII/secret/medical/legal high-stakes data দিয়ে train করার আগে data governance, consent, retention ও deletion plan লিখিত করুন।

## Directory map

```text
kashem/              model, tokenizer, training, data, chat, server
configs/             CPU seed ও lab architecture config
datasets/raw/        আপনার original corpus ও instruction JSONL
datasets/processed/  cleaned corpus
artifacts/tokenizer/ আপনার নিজস্ব trained tokenizer
artifacts/checkpoints/ আপনার নিজস্ব learned weights
scripts/             Windows setup/run helpers
tests/               automated tests
docs/                architecture, roadmap, data and compute plans
```


## Nexus 0.3.1 capability update
বর্ধিত capability modules, status এবং সীমাবদ্ধতার জন্য `README_NEXUS_0_3_BN.md` ও `docs/NEXUS_0_3_ARCHITECTURE_BN.md` দেখুন।
