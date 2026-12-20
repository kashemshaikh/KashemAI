from __future__ import annotations
from dataclasses import dataclass
from typing import Callable
from ..planner import ToolRegistry

@dataclass
class AgentReport:
    role:str; task:str; status:str; result:object=None

class AutonomousTaskAgent:
    def __init__(self,tools:ToolRegistry): self.tools=tools
    def execute(self,tool_name:str,args:dict|None=None,approved=False):
        return self.tools.run(tool_name,args,approved=approved)

class ResearchScientistAgent:
    def __init__(self, researcher:Callable|None=None): self.researcher=researcher
    def investigate(self,question:str):
        if not self.researcher: return AgentReport('research_scientist',question,'backend_required')
        return AgentReport('research_scientist',question,'completed',self.researcher(question))

class SoftwareDeveloperAgent:
    def __init__(self, coder:Callable|None=None): self.coder=coder
    def develop(self,spec:str):
        if not self.coder: return AgentReport('software_developer',spec,'backend_required')
        return AgentReport('software_developer',spec,'completed',self.coder(spec))

class TeamCollaborationAgent:
    def __init__(self, roles:dict[str,Callable]): self.roles=dict(roles)
    def delegate(self,task:str,order:list[str]|None=None):
        reports=[]
        for role in order or list(self.roles):
            if role not in self.roles: raise KeyError(role)
            reports.append(AgentReport(role,task,'completed',self.roles[role](task)))
        return reports

class BrowserAutomationAgent:
    """Requires an explicitly supplied local browser driver; no browser is bundled."""
    def __init__(self,driver=None): self.driver=driver
    def perform(self,action:str,**kwargs):
        if self.driver is None: return AgentReport('browser_automation',action,'backend_required')
        if action not in ('open','read_text','click','type'): raise ValueError('unsupported browser action')
        return AgentReport('browser_automation',action,'completed',self.driver(action,**kwargs))

class ComputerUseAgent:
    """Requires an externally configured, permissioned desktop adapter."""
    def __init__(self,adapter=None): self.adapter=adapter
    def perform(self,action:str,approved=False,**kwargs):
        if not approved: raise PermissionError('explicit user approval required')
        if self.adapter is None: return AgentReport('computer_use',action,'backend_required')
        if action not in ('screenshot','click','type','hotkey'): raise ValueError('unsupported computer action')
        return AgentReport('computer_use',action,'completed',self.adapter(action,**kwargs))
