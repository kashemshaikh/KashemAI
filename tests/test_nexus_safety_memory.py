from kashem.nexus.safety import inspect_input, redact, safe_path
from kashem.nexus.memory import LongTermMemory
import pytest

def test_redaction_and_input_limits():
    assert "[REDACTED]" in redact("api_key=abc123")
    assert inspect_input("hello").allowed
    assert not inspect_input(" ").allowed
    assert not inspect_input("x"*20, max_chars=10).allowed

def test_safe_path_blocks_traversal(tmp_path):
    with pytest.raises(ValueError): safe_path(str(tmp_path), "../escape.txt")

def test_memory_scoped_and_delete(tmp_path):
    m=LongTermMemory(tmp_path/"m.db"); m.add("u1","আমার পছন্দ বাংলা", "profile")
    assert m.search("u1","বাংলা")
    assert not m.search("u2","বাংলা")
    mid=m.search("u1","বাংলা")[0][0]
    assert m.delete("u1",mid)==1
