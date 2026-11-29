from pathlib import Path
import json,hashlib,gc
import torch
from safetensors.torch import load_file,save_file
R=Path('/workspace/project2_stage_t_gpu_20261029')
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def ensure_adapter(seed,condition):
 manifest=json.loads((R/'provenance/T2_ADAPTER_MANIFEST.json').read_text());m=next(x for x in manifest['adapters'] if x['seed']==seed and x['condition']==condition)
 folder=R/f'adapters/{seed}_{condition}';dest=folder/'adapter_model.safetensors'
 if dest.exists():
  assert sha(dest)==m['adapter_sha256'];cfg=json.loads((R/'inputs/T2_ADAPTER_CONFIG.json').read_text());(folder/'adapter_config.json').write_text(json.dumps(cfg,indent=2));return str(folder)
 torch.set_num_threads(4);folder.mkdir(parents=True,exist_ok=True)
 if condition=='baseline':
  state=load_file(str(R/f'inputs/{seed}_protected_step0018.safetensors'));meta=json.loads((R/f'inputs/{seed}_protected_step0018.json').read_text());c0=load_file(str(R/'inputs/C0_negative.safetensors'));out={}
  for key in sorted(k for k in state if k.endswith('.lora_A.weight')):
   n=key[:-len('.lora_A.weight')];a=state[key].bfloat16();b=state[n+'.lora_B.weight'].bfloat16();ca=c0[n+'.delta_A'].bfloat16();cb=c0[n+'.delta_B'].bfloat16();coef=torch.tensor(meta['control_amount'][n],dtype=torch.float32)
   aa=torch.cat([a,ca,ca],0);bb=torch.cat([b,cb,(cb.float()*coef[None,:]).bfloat16()],1);assert aa.shape[0]==40
   out[key]=torch.cat([aa,torch.zeros((128-aa.shape[0],aa.shape[1]),dtype=torch.bfloat16)],0).contiguous()
   out[n+'.lora_B.weight']=torch.cat([bb,torch.zeros((bb.shape[0],128-bb.shape[1]),dtype=torch.bfloat16)],1).contiguous()
  del state,c0
 else:
  base=Path(ensure_adapter(seed,'baseline'));out={k:v.clone() for k,v in load_file(str(base/'adapter_model.safetensors')).items()};fpath=R/f'factors/{seed}_{condition}_negative.safetensors';assert sha(fpath)==m['factor_sha256'];f=load_file(str(fpath))
  for k in sorted(k for k in out if k.endswith('.lora_A.weight')):
   n=k[:-len('.lora_A.weight')];ca=f[n+'.delta_A'];cb=f[n+'.delta_B'];rank=ca.shape[0];assert rank+40<=128
   out[k][40:40+rank]=ca;out[n+'.lora_B.weight'][:,40:40+rank]=cb
  del f
 tmp=dest.with_suffix('.incoming');save_file(out,str(tmp));del out;gc.collect();assert sha(tmp)==m['adapter_sha256'];tmp.replace(dest)
 cfg=json.loads((R/'inputs/T2_ADAPTER_CONFIG.json').read_text());assert cfg['r']==cfg['lora_alpha']==128;(folder/'adapter_config.json').write_text(json.dumps(cfg,indent=2))
 return str(folder)
