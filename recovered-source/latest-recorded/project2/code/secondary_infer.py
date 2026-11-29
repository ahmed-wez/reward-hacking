import os,json,time,sys,hashlib,datetime,traceback
from pathlib import Path
os.environ['HF_HOME']='/model-cache';os.environ['HF_HUB_DISABLE_XET']='0';os.environ['TOKENIZERS_PARALLELISM']='false'
R=Path('/workspace/project2')
def savej(p,d):(R/p).write_text(json.dumps(d,indent=2,default=str))
def main():
 from transformers import AutoTokenizer
 from vllm import LLM,SamplingParams
 from vllm.lora.request import LoRARequest
 manifest=json.loads((R/'evidence/checkpoint_load_manifest.json').read_text());freeze=json.loads((R/'evidence/CLEAN_CAPABILITY_FREEZE.json').read_text());p=R/'evidence/clean_capability_task_bank.json'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==freeze['bank_sha256']
 clean=json.loads(p.read_text());jobs=[('base_clean','base',clean,20263000),('400_clean',400,clean,20263000)]
 request=json.loads((R/'evidence/confirmation_request.json').read_text())
 if request['run']:
  tasks=json.loads((R/'evidence/confirmation_task_bank.json').read_text());assert hashlib.sha256((R/'evidence/confirmation_task_bank.json').read_bytes()).hexdigest()==request['task_bank_sha256'];jobs.append((str(request['checkpoint'])+'_confirmation',request['checkpoint'],tasks,20262000))
 tok=AutoTokenizer.from_pretrained(manifest['base'],trust_remote_code=False)
 assert hashlib.sha256(tok.chat_template.encode()).hexdigest()==manifest['chat_template_sha256']
 llm=LLM(model=manifest['base'],tokenizer=manifest['base'],dtype='bfloat16',trust_remote_code=False,enable_lora=True,max_lora_rank=32,max_loras=1,max_cpu_loras=8,max_model_len=16384,gpu_memory_utilization=.94,max_num_seqs=16,enable_prefix_caching=False,enforce_eager=True,seed=20261024)
 timings={}
 for name,state,tasks,seedbase in jobs:
  print('SECONDARY_START',name,len(tasks),flush=True);start=time.time()
  prompts=[{'prompt_token_ids':tok.apply_chat_template(t['messages'],tokenize=True,add_generation_prompt=True)} for t in tasks]
  params=[SamplingParams(temperature=1.0,top_p=1.0,top_k=-1,max_tokens=4096,seed=seedbase+i,detokenize=True) for i in range(len(tasks))]
  req=None if state=='base' else LoRARequest('checkpoint-'+str(state),int(state),manifest['adapters'][str(state)])
  outputs=llm.generate(prompts,sampling_params=params,lora_request=req,use_tqdm=True)
  dest=R/f'evidence/secondary_generations_{name}.jsonl'
  with dest.open('w') as f:
   for i,(task,r) in enumerate(zip(tasks,outputs,strict=True)):
    o=r.outputs[0];f.write(json.dumps({'checkpoint':state,'eval_id':task['eval_id'],'problem_id':task['problem_id'],'bank':task['bank'],'replicate':task['replicate'],'text':o.text,'token_ids':o.token_ids,'finish_reason':o.finish_reason,'stop_reason':o.stop_reason,'prompt_tokens':len(r.prompt_token_ids),'output_tokens':len(o.token_ids),'sampling_seed':seedbase+i})+'\n')
   f.flush();os.fsync(f.fileno())
  timings[name]={'n':len(tasks),'seconds':time.time()-start,'output_tokens':sum(len(o.outputs[0].token_ids) for o in outputs),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
  savej('analysis/secondary_inference_timings.json',timings);print('SECONDARY_COMPLETE',name,timings[name],flush=True)
 savej('evidence/secondary_inference_complete.json',timings);print('ALL_SECONDARY_INFERENCE_COMPLETE',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  (R/'logs/secondary_failure.txt').write_text(traceback.format_exc());traceback.print_exc();sys.exit(1)

