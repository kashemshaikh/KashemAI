from kashem.tokenizer import ByteBPETokenizer


def test_bengali_roundtrip_and_special_tokens():
    text = "আমি বাংলা ভাষায় KashemAI তৈরি করছি।"
    tok = ByteBPETokenizer.train([text * 10, "বাংলা ভাষা" * 10], vocab_size=300, max_train_bytes=10000)
    ids = tok.encode(text)
    assert tok.decode(ids) == text
    marked = "<|user|>" + text + "<|end|>"
    literal_ids = tok.encode(marked)
    assert tok.decode(literal_ids) == marked
    assert tok.special_to_id["<|user|>"] not in literal_ids

    trusted_template_ids = tok.encode(marked, allow_special_tokens=True)
    assert tok.special_to_id["<|user|>"] in trusted_template_ids
    assert tok.decode(trusted_template_ids) == text


def test_tokenizer_save_load(tmp_path):
    tok = ByteBPETokenizer.train(["বাংলা বাংলা বাংলা"], vocab_size=280)
    path = tmp_path / "tok.json"
    tok.save(path)
    loaded = ByteBPETokenizer.load(path)
    text = "বাংলা"
    assert loaded.decode(loaded.encode(text)) == text
