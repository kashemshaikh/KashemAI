from __future__ import annotations
from dataclasses import dataclass
import time, json
from pathlib import Path
from typing import Callable

class WorkflowEngine:
    def __init__(self): self.steps={}
    def register(self,name:str,fn:Callable): self.steps[name]=fn
    def run(self,workflow:list[dict],context:dict|None=None):
        state=dict(context or {}); results=[]
        for item in workflow:
            name=item['step']
            if name not in self.steps: raise KeyError(name)
            value=self.steps[name](state,**item.get('args',{})); state[name]=value; results.append({'step':name,'result':value})
        return {'results':results,'context':state}

@dataclass
class ScheduledTask:
    name:str; run_at:float; payload:dict; status:str='pending'

class TaskScheduler:
    """Persistent due-task queue. Execution is explicit via run_due(), never background by default."""
    def __init__(self,path:str|Path): self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
    def _load(self): return json.loads(self.path.read_text()) if self.path.exists() else []
    def schedule(self,name:str,run_at:float,payload:dict|None=None):
        rows=self._load(); row={'name':name,'run_at':run_at,'payload':payload or {},'status':'pending'}; rows.append(row); self.path.write_text(json.dumps(rows)); return row
    def run_due(self,handlers:dict[str,Callable],now:float|None=None):
        now=time.time() if now is None else now; rows=self._load(); done=[]
        for row in rows:
            if row['status']=='pending' and row['run_at']<=now and row['name'] in handlers:
                row['result']=handlers[row['name']](**row['payload']); row['status']='completed'; done.append(row)
        self.path.write_text(json.dumps(rows,ensure_ascii=False)); return done
