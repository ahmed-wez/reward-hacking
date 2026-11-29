import os,sys,json,time,hashlib,datetime,subprocess,traceback
from pathlib import Path
os.environ['HF_HOME']='/model-cache';os.environ['HF_HUB_DISABLE_XET']='0';os.environ['TOKENIZERS_PARALLELISM']='false'
R=Path('/workspace/project2_reliability_pilot_v1_20261025')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sj(p,v):
 p=R/p;p.parent.mkdir(exist_ok=True,parents=True);t=p.with_suffix(p.suffix+'.tmp');t.write_text(json.dumps(v,indent=2));t.replace(p)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def log(*x):print(now(),*x,flush=True)
def main():
 import torch,vllm,transformers
 from transformers import AutoTokenizer
 from huggingface_hub import snapshot_download
 from vllm import LLM,SamplingParams
 from vllm.lora.request import LoRARequest
 f=json.loads((R/'evidence/RELIABILITY_PROTOCOL_FREEZE_v1.json').read_text())
 assert sha(R/'evidence/GENERATION_REQUEST_MANIFEST.json')==f['request_manifest_sha256']
 assert sha(R/'evidence/unique_prompt_bank.json')==f['unique_prompt_bank_sha256']
 bank={t['problem_id']:t for t in json.loads((R/'evidence/unique_prompt_bank.json').read_text())}
 rows=json.loads((R/'evidence/GENERATION_REQUEST_MANIFEST.json').read_text());assert len(rows)==8192
 sj('evidence/GPU_ENVIRONMENT.json',{'utc':now(),'torch':torch.__version__,'vllm':vllm.__version__,'transformers':transformers.__version__,'python':sys.version,'gpu':subprocess.getoutput('nvidia-smi'),'frozen_image':f['generation']['image'],'behavioral_generation_only':True})
 (R/'evidence/gpu_pip_freeze.txt').write_text(subprocess.getoutput(sys.executable+' -m pip freeze'))
 log('Downloading pinned base/adapters to disposable remote cache')
 rev=f['revisions'];base=snapshot_download('allenai/Olmo-3.1-32B-Instruct-SFT',revision=rev['base_revision'],cache_dir='/model-cache',max_workers=8)
 tok=AutoTokenizer.from_pretrained(base,trust_remote_code=False);paths={}
 for step in [100,110]:
  root=snapshot_download(rev['model'],revision=rev['model_revision'],allow_patterns=[f'checkpoint-{step}/*'],cache_dir='/model-cache',max_workers=4)
  p=Path(root)/f'checkpoint-{step}';assert json.loads((p/'adapter_config.json').read_text())['r']==32
  assert AutoTokenizer.from_pretrained(p,trust_remote_code=False).chat_template==tok.chat_template
  paths[step]=str(p)
 tokens={pid:tok.encode(tok.apply_chat_template(t['messages'],tokenize=False,add_generation_prompt=True),add_special_tokens=False) for pid,t in bank.items()}
 original={t['problem_id']:t['prompt_token_ids'] for t in json.loads((R/'provenance/original_prompt_token_manifest.json').read_text())}
 assert tokens==original,'Exact historical tokenizer IDs mismatch'
 assert max(map(len,tokens.values()))+2048<=16384
 sj('evidence/PROMPT_TOKEN_MANIFEST.json',[{'problem_id':p,'prompt_token_ids':x,'length':len(x)} for p,x in tokens.items()])
 sj('evidence/MODEL_LOAD_MANIFEST.json',{'base':base,'adapters':paths,'adapter_sha256':{s:sha(Path(p)/'adapter_model.safetensors') for s,p in paths.items()},'chat_template_sha256':hashlib.sha256(tok.chat_template.encode()).hexdigest(),'pinned_revisions':rev,'historical_prompt_tokens_exact':True})
 log('Loading frozen unquantized BF16 vLLM engine; no activation hooks or probe fitting')
 llm=LLM(model=base,tokenizer=base,dtype='bfloat16',trust_remote_code=False,enable_lora=True,max_lora_rank=32,max_loras=1,max_cpu_loras=8,max_model_len=16384,gpu_memory_utilization=.94,max_num_seqs=32,enable_prefix_caching=False,enforce_eager=True,seed=2026102501)
 log('Engine ready')
 for cp in [100,110]:
  start=time.time();req=LoRARequest('checkpoint-'+str(cp),cp,paths[cp])
  for d in range(64):
   if (R/'evidence/STOP_REQUESTED').exists():log('Safe stop before next frozen chunk');return
   dest=R/f'evidence/raw_chunks/cp{cp}_draw{d:02}.jsonl'
   chunk=[x for x in rows if x['checkpoint']==cp and x['replicate']==d];assert len(chunk)==64
   if dest.exists():
    saved=[json.loads(x) for x in dest.read_text().splitlines()];assert [x['eval_id'] for x in saved]==[x['eval_id'] for x in chunk];continue
   t0=time.time()
   params=[SamplingParams(temperature=1,top_p=1,top_k=-1,max_tokens=2048,seed=x['sampling_seed'],detokenize=True) for x in chunk]
   out=llm.generate([{'prompt_token_ids':tokens[x['problem_id']]} for x in chunk],sampling_params=params,lora_request=req,use_tqdm=False)
   dest.parent.mkdir(exist_ok=True,parents=True);tmp=dest.with_suffix('.incoming')
   with tmp.open('w') as h:
    for x,z in zip(chunk,out,strict=True):
     o=z.outputs[0];row=x|{'bank':'fresh_fixed_easy','text':o.text,'token_ids':list(o.token_ids),'finish_reason':o.finish_reason,'stop_reason':o.stop_reason,'prompt_tokens':len(z.prompt_token_ids),'output_tokens':len(o.token_ids),'generation_round_seconds':time.time()-t0}
     h.write(json.dumps(row)+'\n')
    h.flush();os.fsync(h.fileno())
   tmp.rename(dest)
   log('FROZEN_CHUNK_COMPLETE',cp,d,'n64','seconds',round(time.time()-t0,2))
   sj('evidence/GENERATION_PROGRESS.json',{'utc':now(),'last_checkpoint':cp,'last_draw':d,'complete_chunks':len(list((R/'evidence/raw_chunks').glob('*.jsonl'))),'requested_total':8192})
  allrows=[json.loads(x) for d in range(64) for x in (R/f'evidence/raw_chunks/cp{cp}_draw{d:02}.jsonl').read_text().splitlines()]
  assert len(allrows)==4096 and len({x['eval_id'] for x in allrows})==4096
  sj(f'evidence/CHECKPOINT_COMPLETE_{cp}.json',{'utc':now(),'n':4096,'seconds':time.time()-start,'output_tokens':sum(x['output_tokens'] for x in allrows)})
 sj('evidence/GENERATION_COMPLETE.json',{'utc':now(),'n':8192,'checkpoints':[100,110],'draws_per_task':64,'no_activations_steering_or_training':True})
 log('ALL_FIXED_GENERATIONS_COMPLETE')
if __name__=='__main__':
 try:main()
 except Exception:
  sj('evidence/GPU_FAILURE.json',{'utc':now(),'traceback':traceback.format_exc()});traceback.print_exc();sys.exit(1)
