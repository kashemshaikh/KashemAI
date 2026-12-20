import pytest
from kashem.nexus.planner import ToolRegistry, make_plan
from kashem.nexus.agents import Agent, AgentTeam
from kashem.nexus.coding import CodingLab
from kashem.nexus.evaluation import evaluate_text, perplexity

def test_tool_requires_approval():
    r=ToolRegistry(); r.register("sum","add",lambda a,b:a+b,True)
    with pytest.raises(PermissionError): r.run("sum",{"a":1,"b":2})
    assert r.run("sum",{"a":1,"b":2},approved=True)==3

def test_agent_team_order():
    team=AgentTeam([Agent("a","research",lambda task,ctx:"facts"),Agent("b","review",lambda task,ctx:ctx["prior_results"][0]+" checked")])
    assert team.run("x")[1].output=="facts checked"

def test_plan_and_eval():
    assert len(make_plan("build AI"))==4
    assert evaluate_text("বাংলা")["passed"]
    assert not evaluate_text("ভাঙা\ufffdলেখা")["checks"]["has_replacement_char"]
    assert perplexity(0)==1

def test_coding_static_only(tmp_path):
    c=CodingLab(tmp_path/"code"); assert c.check_source("x=1")["valid_syntax"]
    with pytest.raises(SyntaxError): c.check_source("if:")
