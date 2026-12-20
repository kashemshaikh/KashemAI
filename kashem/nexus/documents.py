from __future__ import annotations
import csv, json
from pathlib import Path
from .safety import safe_path

class DocumentReader:
    SUPPORTED={".txt",".md",".json",".csv",".pdf"}
    def __init__(self,workspace="datasets/documents"): self.workspace=str(Path(workspace).resolve()); Path(self.workspace).mkdir(parents=True,exist_ok=True)
    def read(self,relative_path,max_bytes=5_000_000):
        p=safe_path(self.workspace,relative_path)
        if p.suffix.lower() not in self.SUPPORTED: raise ValueError("unsupported document type")
        if not p.is_file() or p.stat().st_size>max_bytes: raise ValueError("missing file or size limit exceeded")
        ext=p.suffix.lower()
        if ext in {".txt",".md"}: return p.read_text(encoding="utf-8",errors="replace")
        if ext==".json": return json.dumps(json.loads(p.read_text(encoding="utf-8")),ensure_ascii=False,indent=2)
        if ext==".csv":
            with p.open(encoding="utf-8-sig",newline="") as f: return "\n".join(" | ".join(row) for row in csv.reader(f))
        try:
            from pypdf import PdfReader
        except ImportError as e: raise RuntimeError("PDF support needs optional pypdf package") from e
        return "\n".join(page.extract_text() or "" for page in PdfReader(str(p)).pages)
