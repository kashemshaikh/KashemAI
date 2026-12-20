# Feature status

| Capability | Status |
|---|---|
| Bengali tokenizer / UTF-8 | Existing Genesis implementation |
| Advanced training | Existing small pretraining/SFT loop; not distributed production trainer |
| Long-term memory | Implemented local SQLite utility |
| Reasoning | Baseline planning scaffold; not learned reasoning |
| Safety/privacy | Basic validation/redaction/path controls; not comprehensive safety |
| Web research | Optional DuckDuckGo HTML query; untrusted result |
| Multi-agent | Deterministic orchestration shell; handlers injected |
| Tool planning | Allowlist and approval gate |
| Self-evaluation | Perplexity and heuristic checks; not factuality judge |
| Coding agent | Static Python syntax inspection only |
| Knowledge graph | Local triples store |
| Document intelligence | TXT/MD/JSON/CSV; optional PDF |
