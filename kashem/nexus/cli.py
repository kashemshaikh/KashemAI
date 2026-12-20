from __future__ import annotations
import argparse, json
from .memory import LongTermMemory
from .knowledge_graph import KnowledgeGraph
from .documents import DocumentReader
from .planner import make_plan
from .evaluation import evaluate_text

def main():
    p=argparse.ArgumentParser(prog="kashem-nexus"); sub=p.add_subparsers(dest="cmd",required=True)
    m=sub.add_parser("memory-add"); m.add_argument("user"); m.add_argument("text")
    q=sub.add_parser("memory-search"); q.add_argument("user"); q.add_argument("query")
    g=sub.add_parser("graph-add"); g.add_argument("subject"); g.add_argument("relation"); g.add_argument("object")
    d=sub.add_parser("document"); d.add_argument("path")
    pl=sub.add_parser("plan"); pl.add_argument("goal")
    ev=sub.add_parser("evaluate"); ev.add_argument("text")
    a=p.parse_args()
    if a.cmd=="memory-add": LongTermMemory().add(a.user,a.text); result={"stored":True}
    elif a.cmd=="memory-search": result=LongTermMemory().search(a.user,a.query)
    elif a.cmd=="graph-add": KnowledgeGraph().add(a.subject,a.relation,a.object); result={"stored":True}
    elif a.cmd=="document": result=DocumentReader().read(a.path)
    elif a.cmd=="plan": result=make_plan(a.goal)
    else: result=evaluate_text(a.text)
    print(json.dumps(result,ensure_ascii=False,default=str,indent=2))
if __name__=="__main__": main()
