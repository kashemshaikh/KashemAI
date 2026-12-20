from __future__ import annotations
import argparse
from .intelligence import AdaptiveIntelligenceEngine, CustomModelBuilder, ModelCompressionEngine
from .sdk import PluginRegistry
from .api import serve_api

def main(argv=None):
    p=argparse.ArgumentParser(prog='kashem-nexus-v3',description='KashemAI Nexus 0.3 utilities')
    sub=p.add_subparsers(dest='cmd',required=True)
    a=sub.add_parser('assess'); a.add_argument('--accuracy',type=float,default=0); a.add_argument('--latency-ms',type=float,default=0)
    m=sub.add_parser('model-config'); m.add_argument('--vocab',type=int,required=True); m.add_argument('--context',type=int,required=True); m.add_argument('--layers',type=int,required=True); m.add_argument('--heads',type=int,required=True); m.add_argument('--width',type=int,required=True)
    c=sub.add_parser('memory-estimate'); c.add_argument('--parameters',type=int,required=True); c.add_argument('--bytes',type=int,default=2)
    x=p.parse_args(argv)
    if x.cmd=='assess': print(AdaptiveIntelligenceEngine().assess({'task_accuracy':x.accuracy,'latency_ms':x.latency_ms}))
    elif x.cmd=='model-config': print(CustomModelBuilder().build_config(x.vocab,x.context,x.layers,x.heads,x.width))
    else: print(ModelCompressionEngine().estimate(x.parameters,x.bytes))

def api_main():
    import argparse
    p=argparse.ArgumentParser(description='Start empty local KashemAI plugin API (register plugins in Python first)'); p.add_argument('--host',default='127.0.0.1'); p.add_argument('--port',type=int,default=8765); p.add_argument('--token',default=None,help='bearer token (or set KASHEM_NEXUS_API_TOKEN)'); a=p.parse_args()
    import os
    token = a.token or os.environ.get('KASHEM_NEXUS_API_TOKEN')
    print('No plugins are registered by the standalone CLI. Import serve_api() and register plugins in your application.')
    if a.host not in {'127.0.0.1', '::1', 'localhost'} and not token:
        p.error('non-loopback binds require --token or KASHEM_NEXUS_API_TOKEN (minimum 32 characters)')
    serve_api(PluginRegistry(),a.host,a.port,token=token)
