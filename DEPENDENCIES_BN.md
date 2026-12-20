# Dependencies and independence boundary

- **PyTorch**: third-party open-source tensor/autograd execution library. It does not provide this project a pretrained language model. No PyTorch model weights are bundled or imported.
- **Python standard library**: tokenizer serialization, JSONL, SQLite, HTTP server and optional DuckDuckGo HTML retrieval.
- **pytest**: optional test runner only.

Model architecture source, initialization, tokenizer training, training loop, data handling, checkpoint wrapper and chat runtime are in this repository. Dependency versions/licenses should be pinned and reviewed before commercial deployment. A later backend port can remove PyTorch, but that is not required to keep the learned KashemAI weights independent from any commercial AI vendor.
