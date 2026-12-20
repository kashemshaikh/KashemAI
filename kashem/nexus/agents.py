from __future__ import annotations
from dataclasses import dataclass
from typing import Callable

@dataclass
class AgentResult:
    agent:str; output:str; status:str="completed"

class Agent:
    def __init__(self,name,role,handler:Callable): self.name=name; self.role=role; self.handler=handler
    def run(self,task,context=None): return AgentResult(self.name,str(self.handler(task,context or {})))

class AgentTeam:
    """Deterministic orchestration shell; agents need a local model handler to be intelligent."""
    def __init__(self,agents=()): self.agents={a.name:a for a in agents}
    def add(self,agent): self.agents[agent.name]=agent
    def run(self,task,order=None):
        names=order or list(self.agents)
        results=[]
        for name in names:
            if name not in self.agents: raise KeyError(name)
            results.append(self.agents[name].run(task,{"prior_results":[r.output for r in results]}))
        return results
