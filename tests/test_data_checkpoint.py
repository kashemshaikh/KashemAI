import json
import torch
from kashem.data import prepare_corpus, PretrainDataset, SFTDataset
from kashem.tokenizer import ByteBPETokenizer
from kashem.config import ModelConfig
from kashem.model import KashemLM
from kashem.checkpoint import save_checkpoint, load_checkpoint


def test_prepare_deduplicates(tmp_path):
    src = tmp_path / "in.txt"
    src.write_text("এটি একটি দীর্ঘ বাংলা পরীক্ষামূলক অনুচ্ছেদ।\n\nএটি একটি দীর্ঘ বাংলা পরীক্ষামূলক অনুচ্ছেদ।\n", encoding="utf-8")
    out = tmp_path / "out.txt"
    stats = prepare_corpus([src], out, min_chars=10)
    assert stats["records_written"] == 1
    assert stats["duplicates"] == 1


def test_datasets_and_checkpoint(tmp_path):
    corpus = tmp_path / "train.txt"
    corpus.write_text(("বাংলা ভাষা এবং গণনা নিয়ে একটি অনুচ্ছেদ।\n\n" * 20), encoding="utf-8")
    tok = ByteBPETokenizer.train([corpus.read_text(encoding="utf-8")], vocab_size=300)
    ds = PretrainDataset(corpus, tok, seq_len=16)
    x, y = ds[0]
    assert x.shape == y.shape == (16,)
    sft_path = tmp_path / "sft.jsonl"
    record = {"messages": [{"role": "user", "content": "বাংলা কী?"},
                            {"role": "assistant", "content": "বাংলা একটি ভাষা।"}]}
    record2 = {"messages": [{"role": "user", "content": "কেন ডেটা দরকার?"},
                             {"role": "assistant", "content": "ভাষা মডেলকে নানা বিষয়, বাক্যরীতি, শব্দের ব্যবহার এবং তথ্যের সম্পর্ক শেখাতে বৈচিত্র্যময়, পরিষ্কার ও অনুমতিপ্রাপ্ত ডেটা দরকার।"}]}
    sft_path.write_text(json.dumps(record, ensure_ascii=False) + "\n" + json.dumps(record2, ensure_ascii=False) + "\n", encoding="utf-8")
    sft = SFTDataset(sft_path, tok, seq_len=64)
    sx, sy = sft[0]
    assert sx.shape == sy.shape
    assert (sy != -100).any()
    from kashem.training import _pad_collate
    px, py = _pad_collate([sft[0], sft[1]])
    assert px.shape == py.shape and px.ndim == 2
    assert (py == -100).any()
    cfg = ModelConfig(vocab_size=tok.vocab_size, max_seq_len=64, d_model=32, n_layers=2, n_heads=4)
    model = KashemLM(cfg)
    path = tmp_path / "checkpoint.pt"
    save_checkpoint(path, model, step=7)
    loaded, payload = load_checkpoint(path)
    assert payload["step"] == 7
    assert loaded.config.vocab_size == tok.vocab_size


def test_prepare_corpus_refuses_to_overwrite_source(tmp_path):
    source = tmp_path / "source.txt"
    original = "এটি একটি যথেষ্ট দীর্ঘ বাংলা পরীক্ষামূলক অনুচ্ছেদ।\n\n"
    source.write_text(original, encoding="utf-8")
    import pytest
    with pytest.raises(ValueError, match="must not overwrite"):
        prepare_corpus([source], source, min_chars=10)
    assert source.read_text(encoding="utf-8") == original


def test_prepare_corpus_is_atomic_when_a_later_source_is_invalid(tmp_path):
    good = tmp_path / "good.txt"
    bad = tmp_path / "bad.jsonl"
    output = tmp_path / "out.txt"
    good.write_text("এটি একটি যথেষ্ট দীর্ঘ বাংলা অনুচ্ছেদ।", encoding="utf-8")
    bad.write_text("{not json}\n", encoding="utf-8")
    output.write_text("previous output", encoding="utf-8")
    import pytest
    with pytest.raises(ValueError, match="invalid JSONL"):
        prepare_corpus([good, bad], output, min_chars=10)
    assert output.read_text(encoding="utf-8") == "previous output"


def test_packaged_cpu_config_resource_exists():
    from importlib import resources
    config = resources.files("kashem").joinpath("configs/cpu_seed.json")
    assert config.is_file()
    assert '"max_seq_len"' in config.read_text(encoding="utf-8")
