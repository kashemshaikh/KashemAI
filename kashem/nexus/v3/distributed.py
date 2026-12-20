"""Distributed-training helpers; launch torchrun externally for multi-node jobs."""
from __future__ import annotations
import os

class DistributedTrainingEngine:
    def environment(self):
        return {'world_size':int(os.getenv('WORLD_SIZE','1')),'rank':int(os.getenv('RANK','0')),'local_rank':int(os.getenv('LOCAL_RANK','0')),'backend':'nccl' if __name__ and _cuda_available() else 'gloo'}
    def initialize(self):
        import torch.distributed as dist
        env=self.environment()
        if env['world_size']>1 and not dist.is_initialized(): dist.init_process_group(backend=env['backend'],init_method='env://')
        return env
    def wrap(self,model,device_ids=None):
        import torch
        from torch.nn.parallel import DistributedDataParallel
        if not torch.distributed.is_initialized(): raise RuntimeError('initialize process group first')
        return DistributedDataParallel(model,device_ids=device_ids)

def _cuda_available():
    try:
        import torch
        return torch.cuda.is_available()
    except Exception: return False
