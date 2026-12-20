# KashemAI Nexus 0.3 Architecture

## Layer map

1. **Model core** — existing KashemLM decoder-only Transformer, tokenizer, checkpoint and training loop.
2. **Cognitive services** — adaptive assessment, explicit reasoning decomposition, self-review hooks, episodic memory, world-state ledger.
3. **Learning operations** — reviewed dataset preparation, synthetic-example templates, experiment logs, compression helpers.
4. **Multimodal contracts** — vision, OCR, ASR, TTS, video and unified modality router. Each requires a locally trained/implemented backend; no remote inference fallback.
5. **Agent operations** — approval-gated tools, research/developer hooks, role delegation, browser and computer adapter contracts.
6. **Automation** — explicit workflow runner and persistent due-task queue.
7. **Infrastructure** — DDP helper, local plugin registry, loopback JSON API, Python SDK, event observability.

## Data/control flow

```text
User / local app
      |
Safety + request validation
      |
KashemLM <----> memory / knowledge / episode stores
      |
Reasoning & task planner
      |
Agent coordinator ---- allowlisted tools (approval gate)
      |                         |
Multimodal backends        workflow / browser / desktop adapters
      |
Evaluation + self-review + observability
      |
Human-reviewed dataset -> training pipeline -> checkpoint registry
```

## Extension contract

- Model-dependent services accept injected Python callables; register a backend only after local training and validation.
- Every tool that changes external state should require explicit approval and emit an audit event.
- Learning pipeline exports reviewed JSONL but never triggers training implicitly.
- Agent roles are deterministic sequential delegates in this release, not autonomous AGI.
- Memory is local and file-backed; configure backups, retention and access controls before multi-user use.

## Threat model and non-goals

The code-execution helper is disabled by default and remains best-effort, not a secure sandbox; explicit opt-in is required even for trusted snippets. The plugin API requires a strong bearer token for non-loopback binds and validates requests, but production deployment still needs TLS termination, authorization, quotas, audit logging, and plugin isolation. Browser/desktop drivers are intentionally not bundled. The world model is explicit state bookkeeping, not a learned simulator. The default deep-thinking engine emits a transparent checklist, not hidden chain-of-thought or guaranteed correct reasoning.
