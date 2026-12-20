"""Backend-neutral multimodal interfaces. No pretrained model is bundled or downloaded."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Any

class BackendUnavailable(RuntimeError): pass
@dataclass
class BackendResult:
    modality:str; status:str; output:Any=None; backend:str|None=None; note:str=''

class BackendRegistry:
    def __init__(self): self._backends={}
    def register(self,modality:str,backend:Callable): self._backends[modality]=backend
    def run(self,modality:str,*args,**kwargs):
        if modality not in self._backends: raise BackendUnavailable(f'No locally trained {modality} backend registered')
        return self._backends[modality](*args,**kwargs)

class VisionIntelligence:
    def __init__(self,registry=None): self.registry=registry or BackendRegistry()
    def analyze(self,image_path):
        p=Path(image_path)
        if not p.is_file(): raise FileNotFoundError(p)
        return self.registry.run('vision',str(p))

class SpeechRecognition:
    def __init__(self,registry=None): self.registry=registry or BackendRegistry()
    def transcribe(self,audio_path):
        p=Path(audio_path)
        if not p.is_file(): raise FileNotFoundError(p)
        return self.registry.run('asr',str(p))

class VoiceGeneration:
    def __init__(self,registry=None): self.registry=registry or BackendRegistry()
    def synthesize(self,text:str,output_path:str):
        if not text.strip(): raise ValueError('text required')
        return self.registry.run('tts',text,output_path)

class MultimodalBrain:
    def __init__(self,registry=None): self.registry=registry or BackendRegistry()
    def process(self,items:list[dict]):
        results=[]
        for item in items:
            modality=item.get('modality')
            if modality not in ('text','image','audio','video'): raise ValueError(f'unsupported modality: {modality}')
            if modality=='text': results.append({'modality':'text','content':str(item.get('content',''))})
            else: results.append({'modality':modality,'result':self.registry.run(modality,item.get('path'))})
        return results

class VideoIntelligence:
    def __init__(self,registry=None): self.registry=registry or BackendRegistry()
    def analyze(self,video_path):
        p=Path(video_path)
        if not p.is_file(): raise FileNotFoundError(p)
        return self.registry.run('video',str(p))

class AdvancedOCR:
    def __init__(self,registry=None): self.registry=registry or BackendRegistry()
    def extract(self,image_path):
        p=Path(image_path)
        if not p.is_file(): raise FileNotFoundError(p)
        return self.registry.run('ocr',str(p))
