"""Deterministic, auditable intelligence components; model-backed behavior is injectable."""
from __future__ import annotations
from dataclasses import dataclass, asdict
from pathlib import Path
import json, math, time, hashlib
from typing import Callable, Any

@dataclass
class Assessment:
    score: float
    weaknesses: list[str]
    recommendations: list[str]

class AdaptiveIntelligenceEngine:
    def assess(self, metrics: dict[str, float]) -> Assessment:
        if not isinstance(metrics, dict):
            raise TypeError("metrics must be a dictionary")
        weaknesses=[]; rec=[]

        # A validation comparison is meaningful only when both measurements
        # were actually supplied and are finite numeric values.
        training_loss = metrics.get("training_loss")
        validation_loss = metrics.get("validation_loss")
        losses_available = all(
            isinstance(value, (int, float)) and math.isfinite(value) and value >= 0
            for value in (training_loss, validation_loss)
        )
        if losses_available and validation_loss > training_loss:
            weaknesses.append('validation_loss_exceeds_training_loss')
            rec.append('review_data_split_and_regularization')

        accuracy = metrics.get('task_accuracy', 0.0)
        if isinstance(accuracy, (int, float)) and math.isfinite(accuracy):
            if accuracy < .7:
                weaknesses.append('low_task_accuracy')
                rec.append('collect_reviewed_examples_for_weak_tasks')
            score=max(0.0,min(1.0,float(accuracy)))
        else:
            score=0.0
            weaknesses.append('task_accuracy_unavailable')
            rec.append('measure_task_accuracy_on_reviewed_evaluation_set')

        latency = metrics.get('latency_ms', 0)
        if isinstance(latency, (int, float)) and math.isfinite(latency) and latency > 2000:
            weaknesses.append('high_latency')
            rec.append('profile_and_consider_model_compression')
        return Assessment(score,weaknesses,rec)

class DeepThinkingEngine:
    """Creates an inspectable problem decomposition; it does not claim hidden reasoning."""
    def __init__(self, solver: Callable[[str,dict],str] | None=None): self.solver=solver
    def solve(self, question: str, context: dict | None=None) -> dict:
        if not question.strip(): raise ValueError('question required')
        steps=['Restate the objective and constraints','Identify known facts and missing information','Generate candidate approaches','Check assumptions and edge cases','Verify the result against the objective']
        answer=self.solver(question,context or {}) if self.solver else None
        return {'question':question,'steps':steps,'answer':answer,'status':'model_answer' if answer is not None else 'decomposition_only'}

class SelfCorrectionEngine:
    def __init__(self, reviewer: Callable[[str],dict] | None=None): self.reviewer=reviewer
    def review(self, draft: str) -> dict:
        if not draft.strip(): raise ValueError('draft required')
        result=self.reviewer(draft) if self.reviewer else {'issues':[], 'corrected_text':draft, 'verified':False}
        return {'draft':draft,**result,'reviewer_configured':self.reviewer is not None}

class WorldModel:
    """Small explicit state-transition model, not a learned physical world simulator."""
    def __init__(self): self.states={}; self.transitions=[]
    def set_state(self,key,value): self.states[key]=value
    def predict(self, changes:dict) -> dict:
        before=dict(self.states); after={**before,**changes}
        return {'before':before,'predicted_after':after,'assumptions':['only supplied state changes are applied'],'confidence':'not_estimated'}
    def record(self,action:str, outcome:str): self.transitions.append({'action':action,'outcome':outcome,'time':time.time()})

class ContinuousLearningPipeline:
    """Dataset curation pipeline. It never silently trains or overwrites a model."""
    def __init__(self, review_required=True): self.review_required=review_required
    def prepare(self, records:list[dict], output:str|Path, approved=False) -> dict:
        if self.review_required and not approved: raise PermissionError('human approval required before dataset export')
        clean=[]; seen=set()
        for r in records:
            text=str(r.get('text','')).strip()
            if not text: continue
            digest=hashlib.sha256(text.encode()).hexdigest()
            if digest not in seen: clean.append({'text':text,'source':str(r.get('source','unspecified'))}); seen.add(digest)
        p=Path(output); p.parent.mkdir(parents=True,exist_ok=True)
        p.write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in clean),encoding='utf-8')
        return {'written':len(clean),'path':str(p),'training_started':False}

class SyntheticDataGenerator:
    def generate(self, templates:list[str], count:int) -> list[dict]:
        if count<0: raise ValueError('count must be non-negative')
        if not templates and count: raise ValueError('templates required')
        return [{'text':templates[i%len(templates)],'synthetic':True,'requires_review':True} for i in range(count)]

class CustomModelBuilder:
    def build_config(self, vocab_size:int, block_size:int, n_layer:int, n_head:int, n_embd:int) -> dict:
        vals=[vocab_size,block_size,n_layer,n_head,n_embd]
        if any(x<=0 for x in vals) or n_embd%n_head: raise ValueError('positive dimensions required and n_embd divisible by n_head')
        return {'vocab_size':vocab_size,'block_size':block_size,'n_layer':n_layer,'n_head':n_head,'n_embd':n_embd}

class ModelCompressionEngine:
    def estimate(self, parameter_count:int, dtype_bytes:int=2) -> dict:
        if parameter_count<0 or dtype_bytes not in (1,2,4,8): raise ValueError('invalid parameter count or dtype size')
        return {'parameters':parameter_count,'bytes_per_parameter':dtype_bytes,'weight_size_bytes':parameter_count*dtype_bytes,'note':'estimate excludes optimizer, activations and runtime overhead'}

class ExperimentTracker:
    def __init__(self,path:str|Path): self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
    def log(self,name:str,config:dict,metrics:dict) -> dict:
        row={'name':name,'config':config,'metrics':metrics,'time':time.time()}
        with self.path.open('a',encoding='utf-8') as f: f.write(json.dumps(row,ensure_ascii=False)+'\n')
        return row
    def list(self):
        if not self.path.exists(): return []
        return [json.loads(x) for x in self.path.read_text(encoding='utf-8').splitlines() if x.strip()]

class Observability:
    def __init__(self): self.events=[]
    def emit(self,component:str,event:str,**fields):
        row={'time':time.time(),'component':component,'event':event,**fields}; self.events.append(row); return row
    def snapshot(self): return {'event_count':len(self.events),'events':list(self.events)}

class EpisodicMemory:
    """Append-only local episode log with simple keyword retrieval."""
    def __init__(self,path:str|Path): self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
    def add(self,actor:str,content:str,tags:list[str]|None=None):
        if not actor.strip() or not content.strip(): raise ValueError('actor and content required')
        row={'actor':actor,'content':content,'tags':tags or [],'time':time.time()}
        with self.path.open('a',encoding='utf-8') as f: f.write(json.dumps(row,ensure_ascii=False)+'\n')
        return row
    def search(self,query:str,limit=20):
        if not self.path.exists(): return []
        terms=query.casefold().split(); rows=[json.loads(x) for x in self.path.read_text(encoding='utf-8').splitlines() if x.strip()]
        hits=[r for r in rows if all(t in (r['content']+' '+' '.join(r['tags'])).casefold() for t in terms)]
        return hits[-limit:]

def quantize_dynamic_cpu(model):
    """Apply PyTorch dynamic int8 quantization to supported Linear/RNN layers on CPU."""
    import torch
    return torch.ao.quantization.quantize_dynamic(model.cpu(), {torch.nn.Linear, torch.nn.LSTM, torch.nn.GRU}, dtype=torch.qint8)
