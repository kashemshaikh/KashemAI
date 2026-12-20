# KashemAI Genesis 0.1 — Model Card

- Model family: decoder-only autoregressive Transformer (custom implementation in this repository).
- Initialization: random; no external pretrained weights.
- Tokenizer: project-specific byte-level BPE trained from supplied user corpus.
- Languages: byte fallback can represent any UTF-8 text; actual language competence depends entirely on training data and optimization. Bengali-first is a data/training objective, not a performance claim.
- Training objective: next-token cross-entropy pretraining; assistant-token-only supervised fine-tuning.
- Intended use: research, local experimentation, training-pipeline development.
- Not intended yet: production assistant, high-stakes decisions, autonomous agents, safety-critical applications.
- Current CPU seed config: small smoke-test scale. Observed sample run was 482,304 parameters (vocabulary depends on the corpus/tokenizer); this is not a capable general-purpose language model.
- Known limitations: no preference optimization, no distributed training, no KV-cache inference, no built-in factuality guarantee, no production security, small Python BPE trainer, limited tool orchestration.
- Data: user-supplied data only; sample corpus is minimal testing material, not a capability dataset.
- External pretrained AI APIs: none. Optional explicit web search uses DuckDuckGo HTML only for retrieval, not generation.
