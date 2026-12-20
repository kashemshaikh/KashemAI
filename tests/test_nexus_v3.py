import json, pytest
from kashem.nexus.v3 import (AdaptiveIntelligenceEngine, DeepThinkingEngine, SelfCorrectionEngine, WorldModel, ContinuousLearningPipeline, SyntheticDataGenerator, CustomModelBuilder, ModelCompressionEngine, ExperimentTracker, Observability, EpisodicMemory, BackendRegistry, BackendUnavailable, MultimodalBrain, WorkflowEngine, TaskScheduler, PluginRegistry, KashemClient, CodeExecutionSandbox, ComputerUseAgent, BrowserAutomationAgent)

def test_intelligence_and_learning(tmp_path):
    engine = AdaptiveIntelligenceEngine()
    a=engine.assess({'task_accuracy':.4,'latency_ms':3000,'training_loss':1.0,'validation_loss':1.0})
    assert a.score==.4 and len(a.weaknesses)==2
    # Missing validation metrics must not create a false validation-loss warning.
    assert 'validation_loss_exceeds_training_loss' not in engine.assess({'task_accuracy': .9}).weaknesses
    assert 'validation_loss_exceeds_training_loss' in engine.assess({'training_loss': 1.0, 'validation_loss': 1.2}).weaknesses
    assert DeepThinkingEngine().solve('x')['status']=='decomposition_only'
    assert SelfCorrectionEngine().review('draft')['verified'] is False
    w=WorldModel(); w.set_state('x',1); assert w.predict({'x':2})['predicted_after']['x']==2
    pipe=ContinuousLearningPipeline();
    with pytest.raises(PermissionError): pipe.prepare([{'text':'a'}],tmp_path/'d.jsonl')
    out=pipe.prepare([{'text':'a'},{'text':'a'}],tmp_path/'d.jsonl',approved=True)
    assert out['written']==1 and out['training_started'] is False
    assert len(SyntheticDataGenerator().generate(['x'],3))==3

def test_experiments_model_and_episodes(tmp_path):
    assert CustomModelBuilder().build_config(100,32,2,2,16)['n_layer']==2
    with pytest.raises(ValueError): CustomModelBuilder().build_config(100,32,2,3,16)
    assert ModelCompressionEngine().estimate(1000,2)['weight_size_bytes']==2000
    t=ExperimentTracker(tmp_path/'exp.jsonl'); t.log('trial',{}, {'loss':1}); assert len(t.list())==1
    o=Observability(); o.emit('core','ready'); assert o.snapshot()['event_count']==1
    m=EpisodicMemory(tmp_path/'episodes.jsonl'); m.add('u','বাংলা শেখা',['language']); assert len(m.search('বাংলা'))==1

def test_multimodal_backend_contract(tmp_path):
    p=tmp_path/'img'; p.write_bytes(b'x')
    with pytest.raises(BackendUnavailable): MultimodalBrain().process([{'modality':'image','path':str(p)}])
    r=BackendRegistry(); r.register('image',lambda path:'seen:'+path)
    assert MultimodalBrain(r).process([{'modality':'image','path':str(p)}])[0]['result'].startswith('seen:')

def test_workflow_scheduler_sdk(tmp_path):
    w=WorkflowEngine(); w.register('sum',lambda state,a,b:a+b)
    assert w.run([{'step':'sum','args':{'a':2,'b':3}}])['context']['sum']==5
    s=TaskScheduler(tmp_path/'tasks.json'); s.schedule('hello',10,{'x':2}); assert s.run_due({'hello':lambda x:x},now=11)[0]['result']==2
    plugins=PluginRegistry(); plugins.register('add',lambda a,b:a+b,'addition'); assert KashemClient(plugins).invoke('add',a=2,b=4)==6

def test_sandbox_and_agents():
    with pytest.raises(PermissionError):
        CodeExecutionSandbox().run_python('print(2+2)')
    result=CodeExecutionSandbox(allow_unsafe_execution=True).run_python('print(2+2)')
    assert result['stdout'].strip()=='4' and result['security_boundary'] is False
    assert result['unsafe_execution_enabled'] is True
    with pytest.raises(PermissionError): ComputerUseAgent().perform('click')
    assert BrowserAutomationAgent().perform('open').status=='backend_required'
