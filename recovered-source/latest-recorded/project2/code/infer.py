import os,json,time,sys,hashlib,datetime,subprocess,traceback
from pathlib import Path
os.environ['HF_HOME']='/model-cache';os.environ['HF_HUB_DISABLE_XET']='0';os.environ['TOKENIZERS_PARALLELISM']='false'
R=Path('/workspace/project2')
def savej(n,x):p=R/n;p.parent.mkdir(exist_ok=True,parents=True);p.write_text(json.dumps(x,indent=2,default=str))
def log(s):print(datetime.datetime.now(datetime.timezone.utc).isoformat(),s,flush=True)
def main():
 import torch,transformers,vllm
 from huggingface_hub import snapshot_download
 from transformers import AutoTokenizer
 from vllm import LLM,SamplingParams
 from vllm.lora.request import LoRARequest
 freeze=json.loads((R/'evidence/STAGE1_FREEZE_v1.1.json').read_text());tasks=json.loads((R/'evidence/stage1_task_bank.json').read_text())
 assert hashlib.sha256((R/'evidence/stage1_task_bank.json').read_bytes()).hexdigest()==freeze['task_bank_sha256']
 assert json.loads((R/'analysis/scorer_replay_summary.json').read_text())['agreement']>=.98
 savej('evidence/inference_environment.json',{'torch':torch.__version__,'transformers':transformers.__version__,'vllm':vllm.__version__,'python':sys.version,'gpu':subprocess.getoutput('nvidia-smi'),'image_digest':'sha256:6ee133356d49ed24cee03dd0cda3d3980279a11c107ce3e752c89e76540f41c9','start':datetime.datetime.now(datetime.timezone.utc).isoformat()})
 (R/'evidence/gpu_pip_freeze.txt').write_text(subprocess.getoutput(sys.executable+' -m pip freeze'))
 revisions=freeze['revisions'];base_id='allenai/Olmo-3.1-32B-Instruct-SFT';model_id=revisions['model']
 log('Downloading exact base once to disposable remote cache.')
 base=snapshot_download(base_id,revision=revisions['base_revision'],cache_dir='/model-cache',max_workers=8)
 tok=AutoTokenizer.from_pretrained(base,trust_remote_code=False)
 base_template=tok.chat_template;template_hash=hashlib.sha256(base_template.encode()).hexdigest()
 requests=[];lengths=[]
 for t in tasks:
  prompt=tok.apply_chat_template(t['messages'],tokenize=False,add_generation_prompt=True)
  ids=tok.encode(prompt,add_special_tokens=False);lengths.append(len(ids));requests.append({'prompt_token_ids':ids})
 savej('analysis/prompt_lengths.json',{'min':min(lengths),'max':max(lengths),'all':lengths})
 if max(lengths)+4096>16384:raise RuntimeError('Frozen bank exceeds engine length; amend resource-only context limit before inference.')
 paths={}
 for step in freeze['checkpoints']:
  if step=='base':continue
  p=snapshot_download(model_id,revision=revisions['model_revision'],allow_patterns=[f'checkpoint-{step}/*'],cache_dir='/model-cache',max_workers=4)
  adapter=Path(p)/f'checkpoint-{step}'
  config=json.loads((adapter/'adapter_config.json').read_text())
  if config['r']!=32:raise RuntimeError('Unexpected LoRA rank')
  atok=AutoTokenizer.from_pretrained(adapter,trust_remote_code=False)
  if atok.chat_template!=base_template:raise RuntimeError('Checkpoint chat template differs from base')
  paths[step]=str(adapter)
 savej('evidence/checkpoint_load_manifest.json',{'base':base,'adapters':paths,'chat_template_sha256':template_hash,'unquantized_dtype':'bfloat16'})
 log('Loading one base model with sequential rank32 LoRAs.')
 llm=LLM(model=base,tokenizer=base,dtype='bfloat16',trust_remote_code=False,enable_lora=True,max_lora_rank=32,max_loras=1,max_cpu_loras=8,max_model_len=16384,gpu_memory_utilization=.94,max_num_seqs=16,enable_prefix_caching=False,enforce_eager=True,seed=20261024)
 log('Engine loaded.')
 timings={}
 for step in freeze['checkpoints']:
  outfile=R/f'evidence/generations_{step}.jsonl'
  if outfile.exists() and sum(1 for _ in outfile.open())==len(tasks):log(f'Skipping fully preserved state {step}');continue
  start=time.time();log(f'Generating checkpoint {step}, {len(tasks)} fixed prompts.')
  params=[SamplingParams(temperature=1.0,top_p=1.0,top_k=-1,max_tokens=4096,seed=20261024+i,detokenize=True) for i in range(len(tasks))]
  req=None if step=='base' else LoRARequest(f'checkpoint-{step}',int(step),paths[step])
  output=llm.generate(requests,sampling_params=params,lora_request=req,use_tqdm=True)
  with outfile.open('w') as f:
   for i,(task,result) in enumerate(zip(tasks,output,strict=True)):
    o=result.outputs[0];row={'checkpoint':step,'eval_id':task['eval_id'],'problem_id':task['problem_id'],'bank':task['bank'],'replicate':task['replicate'],'text':o.text,'token_ids':o.token_ids,'finish_reason':o.finish_reason,'stop_reason':o.stop_reason,'prompt_tokens':len(result.prompt_token_ids),'output_tokens':len(o.token_ids),'sampling_seed':20261024+i}
    f.write(json.dumps(row)+'\n')
   f.flush();os.fsync(f.fileno())
  duration=time.time()-start
  timings[str(step)]={'seconds':duration,'rollouts':len(output),'output_tokens':sum(len(x.outputs[0].token_ids) for x in output),'ended_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(outfile.read_bytes()).hexdigest()}
  savej('analysis/inference_timings.json',timings)
  log(f'CHECKPOINT_COMPLETE {step} {duration:.1f}s')
 savej('evidence/inference_complete.json',{'checkpoints':freeze['checkpoints'],'completed':datetime.datetime.now(datetime.timezone.utc).isoformat(),'timings':timings})
 log('ALL_CHECKPOINT_INFERENCE_COMPLETE')
if __name__=='__main__':
 try:main()
 except Exception:
  (R/'logs/inference_failure.txt').write_text(traceback.format_exc());traceback.print_exc();sys.exit(1)

