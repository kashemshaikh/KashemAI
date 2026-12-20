# KashemAI Nexus 0.3 — Unified AI Ecosystem

KashemAI Nexus 0.3 হলো Genesis/Nexus 0.2-এর উপর তৈরি নিজস্ব Python/PyTorch গবেষণা-কোড ও AI capability foundation। মূল Decoder-only Transformer, tokenizer, training loop এবং 0.2-এর memory/knowledge graph/planner/safety/document/research modules রাখা হয়েছে। নতুন `kashem.nexus.v3` প্যাকেজে ৩০টি নির্বাচিত সক্ষমতার জন্য code foundation, interface, orchestration, পরীক্ষা ও পরিকল্পনা যোগ হয়েছে।

## দ্রুত শুরু (Windows PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e .
pip install pytest
pytest -q
```

মূল CLI:
```powershell
kashem-nexus --help
kashem-nexus-v3 --help
kashem-nexus-v3 assess --accuracy 0.72 --latency-ms 850
kashem-nexus-v3 model-config --vocab 16000 --context 512 --layers 6 --heads 6 --width 384
kashem-nexus-v3 memory-estimate --parameters 80000000 --bytes 2
```

## ৩০টি ফিচারের বাস্তব অবস্থা

| # | ফিচার | Nexus 0.3-এ যা আছে | সীমা |
|---:|---|---|---|
| 1 | Adaptive Intelligence | metrics-ভিত্তিক assessment/recommendation | নিজে weights বদলায় না |
| 2 | Deep Thinking | ধাপভিত্তিক decomposition ও optional solver hook | default-এ reasoning model নয় |
| 3 | Episodic Memory | local append-only episode log ও keyword search | semantic/vector search নয় |
| 4 | Continuous Learning | deduplication ও reviewed dataset export | স্বয়ংক্রিয় training নয়; approval লাগে |
| 5 | Self-Correction | reviewer hook ও unverified fallback | model/reviewer ছাড়া সংশোধন হয় না |
| 6 | Vision | স্থানীয় backend interface | trained vision backend নেই |
| 7 | Speech Recognition | ASR backend interface | trained ASR নেই |
| 8 | Voice Generation | TTS backend interface | trained TTS নেই |
| 9 | Multimodal Brain | modality router | modality backends নিবন্ধন করতে হবে |
| 10 | Autonomous Task Agent | approval-gated tool execution | অনুমোদিত tool ছাড়া কাজ করে না |
| 11 | Distributed Training | torch.distributed process-group/DDP helper | torchrun/cluster configuration দরকার |
| 12 | Code Runner | default-deny, explicit unsafe opt-in, timeout ও POSIX best-effort limits | প্রকৃত নিরাপদ OS sandbox নয় |
| 13 | Observability | structured in-memory event log | production metrics server নয় |
| 14 | World Model | explicit state-transition bookkeeping | learned simulator নয় |
| 15 | Video | video backend interface | trained backend নেই |
| 16 | OCR | OCR backend interface | OCR engine/model সংযুক্ত নয় |
| 17 | Computer Use | approval-gated adapter interface | desktop adapter সংযুক্ত নয় |
| 18 | Browser Automation | driver interface ও action allowlist | browser driver সংযুক্ত নয় |
| 19 | Research Scientist | injectable researcher hook | research model/toolchain প্রয়োজন |
| 20 | Software Developer | injectable coder hook | code model/toolchain প্রয়োজন |
| 21 | Team Collaboration | role-based sequential delegation | parallel/distributed agents নয় |
| 22 | Workflow Automation | registered Python step runner | step functions নিজে register করতে হবে |
| 23 | Task Scheduler | persistent due queue; explicit `run_due` | background daemon নয় |
| 24 | Custom Model Builder | dimension validation/config generation | architecture search/training wizard নয় |
| 25 | Model Compression | memory estimate ও PyTorch dynamic int8 helper | সব layer/accelerator সমর্থিত নয় |
| 26 | Experiment Tracking | JSONL config/metrics log | remote dashboard নয় |
| 27 | Synthetic Data | template-based sample generation | generated data human review চাই |
| 28 | Scientific Computing | Python/PyTorch foundation; extension hooks | symbolic/numerical suite পূর্ণ নয় |
| 29 | API & Plugin | loopback JSON API; non-loopback-এ bearer token বাধ্যতামূলক | TLS, per-plugin authorization ও rate-limit policy proxy-তে দিতে হবে |
| 30 | Developer SDK | Python `KashemClient` facade | public stable SDK contract নয় |

## নিজস্ব মডেল নীতি

এখানে কোনো third-party pretrained LLM বা hosted AI inference API যুক্ত করা হয়নি। Existing KashemLM নিজস্ব random initialization থেকে প্রশিক্ষিত হবে। Multimodal modules কেবল backend contract দেয়; সেগুলোকে কার্যকর করতে KashemAI-এর নিজস্ব dataset, architecture, training এবং evaluation দরকার।

## API নিরাপত্তা

`serve_api()` default-এ `127.0.0.1`-এ bind করে। Non-loopback host-এ bind করতে হলে কমপক্ষে ৩২ অক্ষরের bearer token বাধ্যতামূলক; `serve_api(..., token=...)` অথবা `KASHEM_NEXUS_API_TOKEN` ব্যবহার করুন। Standalone CLI-তে `--token`-ও আছে। Loopback API-তেও token দিলে সব endpoint-এ সেটি যাচাই হয়। Plugin handler অবশ্যই trusted code হতে হবে। Internet-facing deployment-এর জন্য HTTPS/TLS termination, per-plugin authorization, rate limiting, audit logging এবং plugin isolation-সহ reverse proxy/container ব্যবহার করুন।

## Code execution সতর্কতা

`CodeExecutionSandbox` ডিফল্টে code execution বন্ধ রাখে। নিজের trusted snippet চালানোর জন্য স্পষ্টভাবে `CodeExecutionSandbox(allow_unsafe_execution=True)` দিতে হয়। POSIX-এ best-effort resource caps যোগ করা হলেও এটি নিরাপদ container/VM নয়; filesystem, network বা সব OS syscall বন্ধ করে না এবং `security_boundary` সবসময় `False`। অপরিচিত/দূষিত কোড চালাবেন না। সে কাজের জন্য আলাদা unprivileged container/VM, seccomp/AppArmor, filesystem/network policy এবং resource quota আবশ্যক।

বিস্তারিত: `docs/NEXUS_0_3_ARCHITECTURE_BN.md`, `docs/NEXUS_0_3_CPU_GPU_PLAN_BN.md`, `docs/NEXUS_0_3_FEATURE_MATRIX_BN.md`।
