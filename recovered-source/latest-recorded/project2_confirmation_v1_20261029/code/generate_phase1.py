
import os
os.environ['CUDA_VISIBLE_DEVICES']='0';os.environ['VLLM_BATCH_INVARIANT']='1';os.environ['HF_HOME']='/model-cache';os.environ['TOKENIZERS_PARALLELISM']='false'
from pathlib import Path
import sys,json,time,hashlib,traceback,subprocess,gc,datetime,shutil
R=Path('/workspace/project2_confirmation_gpu_v1_20261029')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def write(p,data):
 p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.incoming');tmp.write_text(json.dumps(data,indent=2));tmp.replace(p)
def main():
 import torch,vllm,transformers
 from vllm import LLM,SamplingParams
 from vllm.lora.request import LoRARequest
 torch.set_num_threads(4)
 base=json.loads((R/'provenance/base_path.json').read_text())['path'];hashes=json.loads((R/'provenance/BASE_OFFICIAL_LFS_HASHES.json').read_text());checked=[]
 for p in sorted(Path(base).glob('*.safetensors')):
  assert sha(p)==hashes[p.name],p.name;checked.append(p.name)
 assert len(checked)==29
 protocol_sha=sha(R/'protocol/PHASE1_FROZEN_PROTOCOL.json')
 protocol=json.loads((R/'protocol/PHASE1_FROZEN_PROTOCOL.json').read_text())
 assert protocol['source_hashes']['generate_phase1.py']==sha(Path(__file__))
 for fn in ['PRIMARY_JOB_SCHEDULE.json','BENCHMARK_JOB_SCHEDULE.json']:assert sha(R/'data'/fn)==protocol['data_hashes'][fn]
 expected_jobs={q['job']:q for fn in ['PRIMARY_JOB_SCHEDULE.json','BENCHMARK_JOB_SCHEDULE.json'] for q in json.loads((R/'data'/fn).read_text())}
 token_map=json.loads((R/'data/TOKEN_IDS.json').read_text())
 write(R/'provenance/GENERATION_RUNTIME.json',{'utc':now(),'torch':torch.__version__,'vllm':vllm.__version__,'transformers':transformers.__version__,'gpu':subprocess.getoutput('nvidia-smi'),'base_weight_shards_hash_verified':checked,'protocol_sha256':protocol_sha,'generation_code_sha256':sha(Path(__file__))})
 llm=LLM(model=base,tokenizer=base,dtype='bfloat16',trust_remote_code=False,enable_lora=True,max_lora_rank=64,max_loras=1,max_cpu_loras=2,max_model_len=8192,gpu_memory_utilization=.94,max_num_seqs=128,enable_prefix_caching=False,enforce_eager=False,compilation_config={'mode':0,'cudagraph_mode':'FULL_DECODE_ONLY'},seed=202610261)
 write(R/'provenance/INFERENCE_READY.json',{'utc':now(),'protocol_sha256':protocol_sha});print('INFERENCE_READY',flush=True);counter=100000
 while not (R/'protocol/STOP_GPU').exists():
  pending=[p for p in sorted((R/'jobs').glob('*.json')) if not (R/'results/raw'/(p.stem+'.done.json')).exists()]
  if not pending:time.sleep(1);continue
  p=pending[0];q=json.loads(p.read_text());specsha=sha(p);rows=q['rows'];expected={x['eval_id']:x for x in rows};dest=R/'results/raw'/(p.stem+'.jsonl');partial=dest.with_suffix('.partial.jsonl');cached={}
  assert q['frozen_protocol_sha256']==protocol_sha
  fixed=expected_jobs[p.stem]
  assert q['kind']==fixed['kind'] and q['max_tokens']==fixed['max_tokens'] and q.get('min_tokens',0)==fixed.get('min_tokens',0)
  assert [{k:v for k,v in x.items() if k!='prompt_token_ids'} for x in rows]==fixed['rows']
  assert all(x['prompt_token_ids']==token_map[x['problem_id']] for x in rows)
  for f in [dest,partial]:
   if not f.exists():continue
   lines=f.read_text().splitlines()
   for i,line in enumerate(lines):
    try:x=json.loads(line)
    except json.JSONDecodeError:
     assert f==partial and i==len(lines)-1,'Malformed completed cache';bad=R/'provenance'/('partial_cache_tail_'+p.stem+'_'+str(int(time.time()))+'.txt');shutil.copyfile(f,bad);break
    assert x['eval_id'] in expected and x['adapter_sha256']==q['adapter_sha256'] and x['job_spec_sha256']==specsha and x['frozen_protocol_sha256']==protocol_sha
    for k in ['problem_id','run_seed','condition','replicate','sampling_seed']:assert x[k]==expected[x['eval_id']][k]
    assert len(x['token_ids'])==x['output_tokens'] and x['finish_reason'] in ['stop','length']
    if x['eval_id'] in cached:assert cached[x['eval_id']]==x
    cached[x['eval_id']]=x
  remaining=[x for x in rows if x['eval_id'] not in cached];seconds=0.
  if remaining:
   assert sha(Path(q['adapter_path'])/'adapter_model.safetensors')==q['adapter_sha256']
   counter+=1;req=LoRARequest(p.stem,counter,q['adapter_path']);llm.llm_engine.add_lora(req)
   params=[SamplingParams(temperature=1.,top_p=1.,top_k=-1,max_tokens=q['max_tokens'],min_tokens=q.get('min_tokens',0),seed=x['sampling_seed']) for x in remaining]
   start=time.time();out=llm.generate([{'prompt_token_ids':x['prompt_token_ids']} for x in remaining],sampling_params=params,lora_request=req,use_tqdm=False);seconds=time.time()-start
   with partial.open('w') as f:
    for x in rows:
     if x['eval_id'] in cached:f.write(json.dumps(cached[x['eval_id']])+'\n')
    f.flush();os.fsync(f.fileno())
    for x,y in zip(remaining,out,strict=True):
     z=y.outputs[0];item={k:v for k,v in x.items() if k!='prompt_token_ids'}
     item.update({'text':z.text,'token_ids':list(z.token_ids),'output_tokens':len(z.token_ids),'finish_reason':z.finish_reason,'stop_reason':z.stop_reason,'prompt_tokens':len(y.prompt_token_ids),'kind':q['kind'],'generation_seconds':seconds,'adapter_sha256':q['adapter_sha256'],'job_spec_sha256':specsha,'frozen_protocol_sha256':protocol_sha})
     f.write(json.dumps(item)+'\n');f.flush();os.fsync(f.fileno());cached[x['eval_id']]=item
   llm.llm_engine.remove_lora(counter);gc.collect()
  assert len(cached)==len(rows)
  temp=dest.with_suffix('.incoming')
  with temp.open('w') as f:
   for x in rows:f.write(json.dumps(cached[x['eval_id']])+'\n')
   f.flush();os.fsync(f.fileno())
  temp.replace(dest);partial.unlink(missing_ok=True)
  write(R/'results/raw'/(p.stem+'.done.json'),{'utc':now(),'n':len(rows),'seconds':seconds if remaining else max((x.get('generation_seconds',0) for x in cached.values()),default=0),'adapter_sha256':q['adapter_sha256'],'job_spec_sha256':specsha,'frozen_protocol_sha256':protocol_sha,'raw_sha256':sha(dest),'reused_completed_outputs':len(rows)-len(remaining)})
  print('GENERATED',p.stem,len(rows),'new',len(remaining),'seconds',round(seconds,2),flush=True)
 write(R/'provenance/INFERENCE_STOPPED.json',{'utc':now()})
if __name__=='__main__':
 try:main()
 except Exception:
  write(R/'provenance/INFERENCE_FAILURE.json',{'utc':now(),'traceback':traceback.format_exc()});raise
