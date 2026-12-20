from __future__ import annotations
import ast, py_compile, tempfile
from pathlib import Path
from .safety import safe_path

class CodingLab:
    """Static Python validation only. Never executes submitted code by default."""
    def __init__(self,workspace="artifacts/code_workspace"):
        self.workspace=str(Path(workspace).resolve()); Path(self.workspace).mkdir(parents=True,exist_ok=True)
    def inspect_python(self,relative_path):
        p=safe_path(self.workspace,relative_path)
        if p.suffix != ".py" or not p.is_file(): raise ValueError("expected an existing .py file in workspace")
        source=p.read_text(encoding="utf-8")
        ast.parse(source,filename=str(p))
        return {"valid_syntax":True,"lines":len(source.splitlines()),"execution":"not performed"}
    def check_source(self,source):
        ast.parse(source); return {"valid_syntax":True,"execution":"not performed"}
