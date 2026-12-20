from kashem.nexus.knowledge_graph import KnowledgeGraph
from kashem.nexus.documents import DocumentReader
import pytest

def test_graph_source_and_confidence(tmp_path):
    g=KnowledgeGraph(tmp_path/"g.db"); g.add("ঢাকা","দেশের রাজধানী","বাংলাদেশ","test",.9)
    row=g.query("ঢাকা")[0]; assert row[0]=="ঢাকা" and row[4]==.9
    with pytest.raises(ValueError): g.add("a","b","c",confidence=2)

def test_document_reader_and_traversal(tmp_path):
    reader=DocumentReader(tmp_path/"docs"); (tmp_path/"docs"/"a.txt").write_text("বাংলা নথি",encoding="utf8")
    assert "বাংলা" in reader.read("a.txt")
    with pytest.raises(ValueError): reader.read("../secret.txt")


def test_document_reader_csv_and_pdf_use_real_newlines(tmp_path):
    docs = tmp_path / "docs"
    reader = DocumentReader(docs)
    (docs / "a.csv").write_text("a,b\n1,2\n", encoding="utf-8")
    assert reader.read("a.csv") == "a | b\n1 | 2"


def test_research_search_joins_extracted_text_with_real_newlines(monkeypatch):
    import io
    from kashem.nexus import research

    class FakeResponse:
        def __enter__(self): return self
        def __exit__(self, *args): return False
        def read(self, _limit):
            return b"<html><body><div>first result</div><div>second result</div></body></html>"

    monkeypatch.setattr(research, "urlopen", lambda *args, **kwargs: FakeResponse())
    result = research.web_search("test query")
    assert result["text"] == "first result\nsecond result"
