# KashemAI Genesis — Architecture

## 1. Inference path

`UTF-8 text -> byte-level BPE -> token IDs -> token embedding -> N decoder blocks -> RMSNorm -> language-model head -> next-token sampler -> tokenizer decode`

Each decoder block contains:
- pre-RMSNorm;
- causal multi-head self-attention;
- rotary position embeddings (RoPE);
- residual connection;
- pre-RMSNorm;
- SwiGLU feed-forward network;
- residual connection.

The output embedding can be tied to the input token embedding. There is no encoder, external model call, pretrained adapter, downloaded checkpoint or hosted inference API in this design.

## 2. Learning path

**Pretraining objective:** predict the next token from the previous tokens. For sequence `x[0..T]`, input is `x[0..T-1]` and target is `x[1..T]`.

**SFT objective:** construct role-marked conversation sequences. The loss mask ignores system/user/tool tokens and applies cross-entropy only to assistant response tokens. This teaches response behavior, but it is not a substitute for broad pretraining.

**Future preference phase:** add a preference dataset with chosen/rejected responses; implement DPO or another well-defined objective only after supervised baseline and evaluation exist.

## 3. Tokenizer

A byte-level BPE tokenizer starts with all 256 byte values, so every UTF-8 character is representable without an unknown-token case. Pair merges are trained from the user's corpus. Special markers reserve distinct IDs for system, user, assistant, tool, end, BOS and padding.

Current trainer is a straightforward Python implementation, not production-scale. For a large tokenizer corpus, replace it with a high-throughput trainer while preserving the serialized format or define a versioned migration. Never silently change tokenizer IDs after pretraining.

## 4. Checkpoints

Checkpoint wrapper stores:
- a format version;
- exact model config;
- model state dictionary;
- step number;
- optional optimizer state and metadata.

Writes are atomic via a temporary file then rename. Loads use `weights_only=True`. Store checkpoint hashes, data manifests, config, tokenizer hash, source revision and evaluation results in a future experiment registry.

## 5. Tool boundary

Web search is not part of the neural network. It is an optional, user-triggered retrieval tool. Only the current query is sent to DuckDuckGo; prior conversation history is not sent. Search snippets are labeled untrusted. In a mature agent, tool calling must be learned/tuned and guarded by explicit allowlists, timeout, result validation and audit logs.

## 6. Extending to a large system

Before scaling, add:
- optimized and tested tokenizer implementation;
- streaming/sharded data reader, deduplication, contamination and PII filters;
- reproducible train/validation/test manifests;
- bf16/fp16 mixed precision where hardware supports it;
- distributed data/tensor/pipeline parallel training and fault-tolerant checkpointing;
- optimizer-state sharding, activation checkpointing, efficient attention and inference KV cache;
- experiment tracking, monitoring and independent benchmark suites;
- evaluation and human-feedback pipelines;
- model-serving authentication, rate limiting, observability and secure deployment.

These are future research/engineering milestones, not capabilities that this seed repository already implements.
