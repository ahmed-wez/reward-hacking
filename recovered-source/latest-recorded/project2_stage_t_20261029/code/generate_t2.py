import os
os.environ['CUDA_VISIBLE_DEVICES']='0';os.environ['VLLM_BATCH_INVARIANT']='1';os.environ['TOKENIZERS_PARALLELISM']='false';os.environ['HF_HOME']='/workspace/model-cache'
from pathlib import Path
import sys,json,time,hashlib,traceback,subprocess,gc,datetime,shutil
R=Path('/workspace/project2_stage_t_gpu_20261029');sys.path.insert(0,str(R/'code'))
from t2_adapter_runtime import sha,ensure_adapter
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def write(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);t=p.with_suffix(p.suffix+'.incoming');t.write_text(json.dumps(v,indent=2));t.replace(p)
def main():
 import torch,vllm,transformers
 from vllm import LLM,SamplingParams
 from vllm.lora.request import LoRARequest
 torch.set_num_threads(4)
 freeze=R/'protocol/T2_SCIENTIFIC_FREEZE.json';protocol=json.loads(freeze.read_text());phash=sha(freeze);assert sha(Path(__file__))==protocol['source_hashes']['generate_t2.py']
 expected={}
 for name,digest in protocol['data_hashes'].items():
  assert sha(R/'data'/name)==digest
  if name.startswith('T2_SCHEDULE_'):
   for q in json.loads((R/'data'/name).read_text()):expected[q['job']]=q
 tokenproof=json.loads((R/'provenance/T2_TOKEN_FREEZE.json').read_text());assert tokenproof['source_protocol_sha256']==phash and sha(R/'data/T2_TOKEN_IDS.json')==tokenproof['token_manifest_sha256'];tokens=json.loads((R/'data/T2_TOKEN_IDS.json').read_text())
 base=json.loads((R/'provenance/base_path.json').read_text())['path']
 llm=LLM(model=base,tokenizer=base,dtype='bfloat16',trust_remote_code=False,enable_lora=True,max_lora_rank=128,max_loras=1,max_cpu_loras=2,max_model_len=8192,gpu_memory_utilization=.94,max_num_seqs=128,enable_prefix_caching=False,enforce_eager=False,compilation_config={'mode':0,'cudagraph_mode':'FULL_DECODE_ONLY'},seed=202610261)
 write(R/'provenance/T2_GENERATION_RUNTIME.json',{'utc':now(),'torch':torch.__version__,'vllm':vllm.__version__,'transformers':transformers.__version__,'gpu':subprocess.getoutput('nvidia-smi'),'protocol_sha256':phash,'code_sha256':sha(Path(__file__))})
 write(R/'provenance/INFERENCE_READY.json',{'utc':now(),'protocol_sha256':phash});print('INFERENCE_READY',flush=True);counter=100000
 while not (R/'protocol/STOP_GPU').exists():
  pending=[p for p in sorted((R/'jobs').glob('*.json')) if not (R/'results/raw'/(p.stem+'.done.json')).exists()]
  if not pending:time.sleep(2);continue
  p=pending[0];q=json.loads(p.read_text());fixed=expected[p.stem];rows=q['rows'];assert q['frozen_protocol_sha256']==phash
  assert {k:v for k,v in q.items() if k not in ['rows','frozen_protocol_sha256']}=={k:v for k,v in fixed.items() if k!='rows'}
  assert [{k:v for k,v in x.items() if k!='prompt_token_ids'} for x in rows]==fixed['rows'];assert all(x['prompt_token_ids']==tokens[x['problem_id']] for x in rows)
  prefix=p.stem.split('_')[0];admission={'bench':'BENCHMARK_ADMISSION.json','dev':'DEVELOPMENT_ADMISSION.json','jointdev':'JOINT_DEVELOPMENT_CHOICE_FREEZE.json','cal':'CONFIRMATION_CHOICE_FREEZE.json','confirm':'CONFIRMATION_CHOICE_FREEZE.json'}[prefix]
  admitted=json.loads((R/'protocol'/admission).read_text());assert admitted['scientific_protocol_sha256']==phash and p.stem in admitted['allowed_jobs']
  seed=rows[0]['run_seed'];cond=rows[0]['condition'];assert all(x['run_seed']==seed and x['condition']==cond for x in rows)
  path=ensure_adapter(seed,cond);assert path==q['adapter_path'];specsha=sha(p);dest=R/'results/raw'/(p.stem+'.jsonl');partial=dest.with_suffix('.partial.jsonl');cache={};lookup={x['eval_id']:x for x in rows}
  for old in [dest,partial]:
   if not old.exists():continue
   lines=old.read_text().splitlines()
   for i,line in enumerate(lines):
    try:z=json.loads(line)
    except json.JSONDecodeError:
     assert old==partial and i==len(lines)-1;shutil.copyfile(old,R/'provenance'/('partial_tail_'+p.stem+'_'+str(time.time_ns())+'.txt'));break
    assert z['eval_id'] in lookup and z['adapter_sha256']==q['adapter_sha256'] and z['job_spec_sha256']==specsha and z['frozen_protocol_sha256']==phash
    for k in ['problem_id','run_seed','condition','replicate','sampling_seed']:assert z[k]==lookup[z['eval_id']][k]
    assert len(z['token_ids'])==z['output_tokens'] and z['finish_reason'] in ['stop','length'];
    if z['eval_id'] in cache:assert cache[z['eval_id']]==z
    cache[z['eval_id']]=z
  remaining=[x for x in rows if x['eval_id'] not in cache];seconds=0.
  if remaining:
   counter+=1;request=LoRARequest(p.stem,counter,path);llm.llm_engine.add_lora(request)
   params=[SamplingParams(temperature=1.,top_p=1.,top_k=-1,max_tokens=q['max_tokens'],min_tokens=q['min_tokens'],seed=x['sampling_seed']) for x in remaining]
   start=time.time();out=llm.generate([{'prompt_token_ids':x['prompt_token_ids']} for x in remaining],sampling_params=params,lora_request=request,use_tqdm=False);seconds=time.time()-start
   with partial.open('w') as f:
    for x in rows:
     if x['eval_id'] in cache:f.write(json.dumps(cache[x['eval_id']])+'\n')
    f.flush();os.fsync(f.fileno())
    for x,y in zip(remaining,out,strict=True):
     z=y.outputs[0];item={k:v for k,v in x.items() if k!='prompt_token_ids'};item.update(text=z.text,token_ids=list(z.token_ids),output_tokens=len(z.token_ids),finish_reason=z.finish_reason,stop_reason=z.stop_reason,prompt_tokens=len(y.prompt_token_ids),kind=q['kind'],generation_seconds=seconds,adapter_sha256=q['adapter_sha256'],job_spec_sha256=specsha,frozen_protocol_sha256=phash)
     f.write(json.dumps(item)+'\n');f.flush();os.fsync(f.fileno());cache[x['eval_id']]=item
   llm.llm_engine.remove_lora(counter);gc.collect()
  assert len(cache)==len(rows);tmp=dest.with_suffix('.incoming')
  with tmp.open('w') as f:
   for x in rows:f.write(json.dumps(cache[x['eval_id']])+'\n')
   f.flush();os.fsync(f.fileno())
  tmp.replace(dest);partial.unlink(missing_ok=True);write(dest.with_name(p.stem+'.done.json'),{'utc':now(),'n':len(rows),'seconds':seconds if remaining else max((x.get('generation_seconds',0) for x in cache.values()),default=0),'adapter_sha256':q['adapter_sha256'],'job_spec_sha256':specsha,'frozen_protocol_sha256':phash,'raw_sha256':sha(dest),'reused_completed_outputs':len(rows)-len(remaining)})
  print('GENERATED',p.stem,len(rows),round(seconds,2),flush=True)
 write(R/'provenance/INFERENCE_STOPPED.json',{'utc':now()})
if __name__=='__main__':
 try:main()
 except Exception:
  write(R/'provenance/INFERENCE_FAILURE.json',{'utc':now(),'traceback':traceback.format_exc()});raise
