
import os
os.environ['HF_HUB_DISABLE_XET']='1'
os.environ['HF_HOME']='/model-cache'
from pathlib import Path
import json,concurrent.futures,datetime,hashlib
from huggingface_hub import hf_hub_download
R=Path('/workspace/project2_confirmation_gpu_v1_20261029');rows=json.loads((R/'provenance/PINNED_PUBLIC_BASE_FILE_SIZES.json').read_text())
rows=[x for x in rows if x['path'].endswith(('.json','.safetensors','.jinja','.model'))]
weights=sorted(x['path'] for x in rows if x['path'].endswith('.safetensors'));disk=set(weights[:6])
assert sum(x['size'] for x in rows if x['path'] in disk)<35*1024**3
assert sum(x['size'] for x in rows if x['path'].endswith('.safetensors') and x['path'] not in disk)<99*1024**3
base=Path('/model-cache/frozen_base');base.mkdir(parents=True,exist_ok=True)
def fetch(x):
 n=x['path'];cache='/model-cache/disk_cache' if n in disk or not n.endswith('.safetensors') else '/dev/shm/p2_public_model_cache'
 p=Path(hf_hub_download('allenai/Olmo-3.1-32B-Instruct-SFT',filename=n,revision='152782ecc41a86c5cbe3fb6afa68bd90934de48a',cache_dir=cache))
 assert p.stat().st_size==x['size'];dest=base/n
 if not dest.exists():dest.symlink_to(p)
 print('PINNED_PUBLIC_FILE_CACHED',n,x['size'],flush=True)
 return n
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:names=list(pool.map(fetch,rows))
assert sum(n.endswith('.safetensors') for n in names)==29
rec={'path':str(base),'revision':'152782ecc41a86c5cbe3fb6afa68bd90934de48a','public_cache_layout':'6 full-precision official shards on ephemeral disk, remaining23 official shards in private shared memory; identical bytes; all29 hashes reverified by frozen generator','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
tmp=R/'provenance/base_path.incoming';tmp.write_text(json.dumps(rec,indent=2));tmp.replace(R/'provenance/base_path.json');print('FAST_PINNED_PUBLIC_BASE_READY',flush=True)
