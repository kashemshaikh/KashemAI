import torch
from kashem.config import ModelConfig
from kashem.model import KashemLM


def small_config(vocab=280):
    return ModelConfig(vocab_size=vocab, max_seq_len=32, d_model=32, n_layers=2, n_heads=4)


def test_forward_and_backward():
    model = KashemLM(small_config())
    x = torch.randint(0, 280, (2, 12))
    y = torch.randint(0, 280, (2, 12))
    logits, loss = model(x, y)
    assert logits.shape == (2, 12, 280)
    assert loss is not None and torch.isfinite(loss)
    loss.backward()
    assert model.token_embedding.weight.grad is not None


def test_model_rejects_too_long_input():
    model = KashemLM(small_config())
    try:
        model(torch.zeros((1, 33), dtype=torch.long))
    except ValueError as exc:
        assert "max_seq_len" in str(exc)
    else:
        raise AssertionError("expected sequence length error")


def test_generate_shape():
    model = KashemLM(small_config()).eval()
    x = torch.randint(0, 280, (1, 5))
    out = model.generate(x, max_new_tokens=3, temperature=1.0, top_k=10)
    assert out.shape == (1, 8)
