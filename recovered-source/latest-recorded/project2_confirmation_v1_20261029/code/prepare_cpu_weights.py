
from pathlib import Path
import os,sys,json,subprocess,concurrent.futures,hashlib,datetime
os.environ['HF_HOME']='/workspace/model-cache';os.environ['HF_XET_CACHE']='/tmp/p2_xet';os.environ['HF_XET_NUM_CONCURRENT_RANGE_GETS']='4';os.environ['HF_XET_CHUNK_CACHE_SIZE_BYTES']='0';os.environ['HF_HUB_DISABLE_PROGRESS_BARS']='1'
R=Path('/workspace/project2_confirmation_gpu_v1_20261029')
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def download():
 from huggingface_hub import snapshot_download
 base=snapshot_download('allenai/Olmo-3.1-32B-Instruct-SFT',revision='152782ecc41a86c5cbe3fb6afa68bd90934de48a',cache_dir='/workspace/model-cache',allow_patterns=['*.json','*.safetensors','*.jinja','*.model'],max_workers=4)
 (R/'provenance/base_path.json').write_text(json.dumps({'path':base,'revision':'152782ecc41a86c5cbe3fb6afa68bd90934de48a'}))
 print('PUBLIC_BASE_DOWNLOAD_COMPLETE',flush=True);return base
def reconstruct():
 f=(R/'logs/reconstruct_cpu.log').open('a')
 subprocess.run(['python3','-u',str(R/'code/reconstruct_frozen_on_cpu.py')],stdout=f,stderr=subprocess.STDOUT,check=True)
 print('ALL16_ADAPTERS_RECONSTRUCTED',flush=True)
def main():
 import huggingface_hub,safetensors
 print('CPU_PREPARATION_VERSIONS',huggingface_hub.__version__,safetensors.__version__,flush=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  a=pool.submit(download);b=pool.submit(reconstruct);base=a.result();b.result()
 expected=json.loads((R/'provenance/BASE_OFFICIAL_LFS_HASHES.json').read_text())
 paths=sorted(Path(base).glob('*.safetensors'));assert len(paths)==29
 def verify(p):
  assert sha(p)==expected[p.name],p.name;print('OFFICIAL_BASE_HASH_PASS',p.name,flush=True);return p.name
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:verified=list(pool.map(verify,paths))
 assert json.loads((R/'provenance/RECONSTRUCTION_NEW_HOST_VERIFIED.json').read_text())['all16hashes_match_original_models']
 rec={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'base_shards_verified':verified,'all16_frozen_models_byte_identical':True,'ready_for_GPU_inference':True,'no_model_generations_during_CPU_preparation':True}
 (R/'provenance/CPU_PREPARATION_COMPLETE.json').write_text(json.dumps(rec,indent=2));print('CPU_PREPARATION_COMPLETE',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  import traceback
  (R/'provenance/CPU_PREPARATION_FAILURE.json').write_text(json.dumps({'traceback':traceback.format_exc()},indent=2));raise
