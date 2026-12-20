from __future__ import annotations
import sqlite3, time
from pathlib import Path

class LongTermMemory:
    """Explicitly scoped local memory. No remote sync; caller controls what is stored."""
    def __init__(self, path="artifacts/memory.sqlite3"):
        self.path = str(path); Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self._db() as db:
            db.execute("CREATE TABLE IF NOT EXISTS memories(id INTEGER PRIMARY KEY, user_id TEXT NOT NULL, kind TEXT NOT NULL, content TEXT NOT NULL, created REAL NOT NULL)")
            db.execute("CREATE INDEX IF NOT EXISTS idx_memory_user ON memories(user_id, created)")
    def _db(self):
        db=sqlite3.connect(self.path); db.execute("PRAGMA journal_mode=WAL"); return db
    def add(self, user_id, content, kind="note"):
        if not user_id or not content.strip(): raise ValueError("user_id and content required")
        with self._db() as db: db.execute("INSERT INTO memories(user_id,kind,content,created) VALUES(?,?,?,?)",(user_id,kind,content,time.time()))
    def search(self, user_id, query, limit=10):
        terms=[x.lower() for x in query.split() if len(x)>1]
        with self._db() as db: rows=db.execute("SELECT id,kind,content,created FROM memories WHERE user_id=? ORDER BY created DESC LIMIT 500",(user_id,)).fetchall()
        ranked=[]
        for row in rows:
            score=sum(row[2].lower().count(t) for t in terms)
            if score: ranked.append((score,row))
        return [r for _,r in sorted(ranked,key=lambda x:(-x[0],-x[1][3]))[:limit]]
    def delete(self, user_id, memory_id):
        with self._db() as db: return db.execute("DELETE FROM memories WHERE user_id=? AND id=?",(user_id,memory_id)).rowcount
    def clear(self, user_id):
        with self._db() as db: return db.execute("DELETE FROM memories WHERE user_id=?",(user_id,)).rowcount
