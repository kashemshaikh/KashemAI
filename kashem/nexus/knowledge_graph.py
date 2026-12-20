from __future__ import annotations
import sqlite3
from pathlib import Path

class KnowledgeGraph:
    """Small local entity-relation graph; facts retain source and confidence."""
    def __init__(self,path="artifacts/knowledge.sqlite3"):
        self.path=str(path); Path(self.path).parent.mkdir(parents=True,exist_ok=True)
        with self.db() as c:
            c.execute("CREATE TABLE IF NOT EXISTS facts(id INTEGER PRIMARY KEY, subject TEXT, relation TEXT, object TEXT, source TEXT, confidence REAL)")
            c.execute("CREATE INDEX IF NOT EXISTS fact_subject ON facts(subject)")
    def db(self): return sqlite3.connect(self.path)
    def add(self,subject,relation,obj,source="user",confidence=1.0):
        if not 0<=confidence<=1: raise ValueError("confidence must be 0..1")
        with self.db() as c: c.execute("INSERT INTO facts(subject,relation,object,source,confidence) VALUES(?,?,?,?,?)",(subject,relation,obj,source,confidence))
    def query(self,term,limit=30):
        with self.db() as c: return c.execute("SELECT subject,relation,object,source,confidence FROM facts WHERE subject LIKE ? OR object LIKE ? LIMIT ?",(f"%{term}%",f"%{term}%",limit)).fetchall()
