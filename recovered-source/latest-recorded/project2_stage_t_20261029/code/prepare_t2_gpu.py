from pathlib import Path
import os,json,sys,datetime,concurrent.futures,traceback,hashlib
os.environ['HF_HOME']='/workspace/model-cache';os.environ['HF_XET_CACHE']='/tmp/stage_t_xet';os.environ['HF_XET_CHUNK_CACHE_SIZE_BYTES']='0';os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
R=Path('/workspace/project2_stage_t_gpu_20261029');sys.path.insert(0,str(R/'code'))
from t2_adapter_runtime import sha,ensure_adapter
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def download():
 from huggingface_hub import snapshot_download
 p=snapshot_download('allenai/Olmo-3.1-32B-Instruct-SFT',revision='152782ecc41a86c5cbe3fb6afa68bd90934de48a',cache_dir='/workspace/model-cache',allow_patterns=['*.json','*.safetensors','*.jinja','*.model'],max_workers=4)
 expected=json.loads((R/'provenance/T2_BASE_OFFICIAL_LFS_HASHES.json').read_text());files=sorted(Path(p).glob('*.safetensors'));assert len(files)==29
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
  checks=list(pool.map(lambda f:(f.name,sha(f)),files))
 assert dict(checks)==expected
 (R/'provenance/base_path.json').write_text(json.dumps({'path':p,'revision':'152782ecc41a86c5cbe3fb6afa68bd90934de48a','official_shards_verified':29},indent=2));print('BASE29_SHARDS_VERIFIED',flush=True);return p
def models():
 done=[]
 for seed in [202610261,202610262]:
  for cond in ['baseline','A','A_half','A_random','A_adjacent','A_half_random','A_half_adjacent','B','B_random','B_adjacent']:
   ensure_adapter(seed,cond);done.append([seed,cond]);print('INITIAL_ADAPTER_VERIFIED',seed,cond,flush=True)
 return done
def main():
 protocol=json.loads((R/'protocol/T2_SCIENTIFIC_FREEZE.json').read_text())
 for fn in ['prepare_t2_gpu.py','t2_adapter_runtime.py']:assert sha(R/'code'/fn)==protocol['source_hashes'][fn]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  a=pool.submit(download);b=pool.submit(models);base=a.result();adapters=b.result()
 from transformers import AutoTokenizer
 tokenizer=AutoTokenizer.from_pretrained(base,trust_remote_code=False);tasks=[]
 for fn in ['T2_PUBLIC_TASK_BANK.json','T2_BENCHMARK_PUBLIC_TASKS.json']:
  assert sha(R/'data'/fn)==protocol['data_hashes'][fn];tasks+=json.loads((R/'data'/fn).read_text())
 tokens={}
 for t in tasks:
  assert 'target' not in t
  tokens[t['problem_id']]=tokenizer.encode(tokenizer.apply_chat_template(t['messages'],tokenize=False,add_generation_prompt=True),add_special_tokens=False)
 assert max(map(len,tokens.values()))<=4096
 parity=json.loads((R/'data/T2_TOKENIZER_PARITY_TASKS.json').read_text());expected=json.loads((R/'data/T2_TOKENIZER_EXPECTED_IDS.json').read_text())
 for t in parity:
  ids=tokenizer.encode(tokenizer.apply_chat_template(t['messages'],tokenize=False,add_generation_prompt=True),add_special_tokens=False);assert ids==expected[t['problem_id']]
 (R/'data/T2_TOKEN_IDS.json').write_text(json.dumps(tokens))
 receipt={'utc':now(),'source_protocol_sha256':sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json'),'token_manifest_sha256':sha(R/'data/T2_TOKEN_IDS.json'),'historical_prompt_token_parity':len(parity),'max_prompt_tokens':max(map(len,tokens.values())),'public_task_count':len(tasks),'official_shards_verified':29,'initial_adapters_verified':adapters,'hidden_targets_on_GPU':False}
 (R/'provenance/T2_TOKEN_FREEZE.json').write_text(json.dumps(receipt,indent=2));(R/'provenance/GPU_PREPARATION_COMPLETE.json').write_text(json.dumps(receipt,indent=2));print('GPU_PREPARATION_COMPLETE',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  (R/'provenance/GPU_PREPARATION_FAILURE.json').write_text(json.dumps({'utc':now(),'traceback':traceback.format_exc()},indent=2));raise
