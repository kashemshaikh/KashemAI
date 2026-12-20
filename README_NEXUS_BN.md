# KashemAI Nexus 0.2 — বাংলা উন্নয়ন সংস্করণ

KashemAI Nexus হলো Genesis 0.1-এর ওপর নির্মিত একটি গবেষণা-প্রোটোটাইপ। কোনো তৃতীয় পক্ষের pretrained model বা AI inference API ব্যবহার করে না। বর্তমান ভাষা মডেলটি আগের Genesis-এর নিজস্ব random-initialized Transformer; এই repository-র নতুন capability modules সেই মডেলকে স্বয়ংক্রিয়ভাবে ChatGPT-সমমানের করে না।

## নতুন মডিউল
- Advanced training foundation: আগের pretraining/SFT engine ও checkpoint workflow বজায় আছে; নতুন evaluator perplexity ও heuristic checks দেয়।
- Bengali language: UTF-8/BPE tokenizer ও corpus pipeline আগের Genesis থেকে বজায়।
- Long-term memory: SQLite, user-scoped, local, explicit add/search/delete/clear.
- Reasoning/planning: auditable baseline plan; এটি এখনো learned reasoning engine নয়।
- Safety/privacy: input limits, basic secret redaction, path traversal guard.
- Deep research: optional DuckDuckGo public HTML search; query বাইরে যায়, chat history নয়। Search output untrusted।
- Multi-agent: deterministic handler orchestration shell; intelligent agent behavior-এর জন্য ভবিষ্যতে local model integration দরকার।
- Tool planner: allowlist registry এবং explicit approval.
- Self-evaluation: loss/perplexity ও heuristic text checks; factuality benchmark নয়।
- Coding lab: Python AST syntax check; submitted code execute করে না।
- Knowledge graph: local SQLite triples with source/confidence.
- Document intelligence: TXT/MD/JSON/CSV; PDF-এর জন্য optional `pip install pypdf`.

## Setup
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
pip install pytest
pytest -q
```
PyTorch CPU wheel install করুন আপনার OS/Python অনুযায়ী PyTorch-এর official install selector থেকে। GPU-এর ক্ষেত্রে CUDA-compatible wheel ও matching NVIDIA driver দরকার। কোনো pretrained model download করা হয় না।

## CLI examples
```bash
kashem-nexus plan "বাংলা AI assistant তৈরি"
kashem-nexus memory-add user1 "ব্যবহারকারী বাংলা পছন্দ করেন"
kashem-nexus memory-search user1 "বাংলা"
kashem-nexus graph-add "ঢাকা" "দেশের রাজধানী" "বাংলাদেশ"
kashem-nexus evaluate "বাংলায় একটি নমুনা"
```
Document files `datasets/documents/`-এ রেখে:
```bash
kashem-nexus document example.txt
```

## CPU/GPU
- CPU: tokenizer, data cleaning, unit tests, ছোট model smoke training, local memory/search, static code analysis.
- GPU: বড় Transformer pretraining/SFT, batch throughput, mixed precision ও distributed training.
- প্রথমে CPU correctness; পরে single GPU profiling; তারপর multi-GPU. Model size বাড়ানোর আগে data quality, validation ও reproducibility প্রমাণ করুন।

## গুরুত্বপূর্ণ সীমাবদ্ধতা
এই সংস্করণে web search provider-কে সরাসরি query পাঠায়। Search result নিজে যাচাইকৃত সত্য নয়। Multi-agent, planning ও reasoning module orchestration scaffolding—নিজে থেকে বুদ্ধিমান নয়। Coding agent নিরাপদে static syntax check করে; arbitrary code execution বন্ধ। Vision, voice, autonomous computer control এবং production-grade distributed training এখনো নেই.
