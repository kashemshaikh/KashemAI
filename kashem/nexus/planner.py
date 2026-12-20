from __future__ import annotations
from dataclasses import dataclass
from typing import Callable

@dataclass
class Tool:
    name:str; description:str; fn:Callable; requires_approval:bool=True

class ToolRegistry:
    def __init__(self): self._tools={}
    def register(self,name,description,fn,requires_approval=True):
        if name in self._tools: raise ValueError("duplicate tool")
        self._tools[name]=Tool(name,description,fn,requires_approval)
    def describe(self): return [{"name":t.name,"description":t.description,"requires_approval":t.requires_approval} for t in self._tools.values()]
    def run(self,name,args=None,approved=False):
        if name not in self._tools: raise KeyError("tool not allowlisted")
        tool=self._tools[name]
        if tool.requires_approval and not approved: raise PermissionError("explicit approval required")
        return tool.fn(**(args or {}))

def make_plan(goal:str):
    if not goal.strip(): raise ValueError("goal required")
    # Transparent baseline planner, not a learned reasoning model.
    return [{"step":1,"task":"Clarify the goal and constraints","status":"pending"},{"step":2,"task":"Gather relevant information and tools","status":"pending"},{"step":3,"task":"Execute the smallest safe action","status":"pending"},{"step":4,"task":"Verify the result and report limitations","status":"pending"}]
