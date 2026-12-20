# KashemAI Nexus Architecture (বাংলা)

## স্তর
1. Interface: Genesis-এর local browser/server ও CLI.
2. Input gateway: safety.inspect_input, size limits, redaction.
3. Language brain: Genesis-এর tokenizer + random-init KashemLM.
4. Capability services: memory, knowledge graph, document reader, research, planner, coding static analyzer.
5. Orchestration: AgentTeam; handlers explicit dependency injection.
6. Evaluation: perplexity, syntax/format checks, external Bengali benchmark harness (পরবর্তী কাজ).
7. Training: existing pretraining/SFT loop, checkpoints; CPU/GPU device selection.

## Trust boundaries
- Documents এবং web results untrusted input; prompt injection থাকতে পারে।
- ToolRegistry allowlist ছাড়া tool চালায় না; approval default true.
- CodingLab source parse করে, execute করে না.
- Memory user_id দিয়ে scope করা; production deployment-এ authentication/encryption/access-control যোগ করা আবশ্যক।
- Web query third-party search provider-এ যায়; sensitive data query-তে পাঠাবেন না।

## Capability status
Implemented as local utility modules: memory, graph, docs, safety primitives, search fetch, tool registry, agent orchestration, heuristic evaluation, syntax checker.
Not yet implemented: trained reasoning policy, autonomous agent decision model, factual verifier, sandboxed code execution, multimodal models, production-grade auth/encryption, distributed multi-node trainer.
