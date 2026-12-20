"""Small local plugin/API registry and Python SDK surface."""
from __future__ import annotations
from typing import Callable

class PluginRegistry:
    def __init__(self): self._plugins={}
    def register(self,name:str,handler:Callable,description=''):
        if name in self._plugins: raise ValueError('plugin already registered')
        self._plugins[name]={'handler':handler,'description':description}
    def list(self): return [{'name':k,'description':v['description']} for k,v in self._plugins.items()]
    def call(self,name:str,**kwargs):
        if name not in self._plugins: raise KeyError(name)
        return self._plugins[name]['handler'](**kwargs)

class KashemClient:
    def __init__(self,plugins:PluginRegistry): self.plugins=plugins
    def invoke(self,plugin:str,**kwargs): return self.plugins.call(plugin,**kwargs)
