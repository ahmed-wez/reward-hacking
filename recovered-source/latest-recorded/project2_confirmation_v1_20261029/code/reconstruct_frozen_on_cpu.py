
from pathlib import Path
import json,sys,gc,hashlib,torch
from safetensors.torch import load_file,save_file
R=Path('/workspace/project2_confirmation_gpu_v1_20261029')
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def main():
 torch.set_num_threads(4)
 manifest=json.loads((R/'provenance/ADAPTER_MANIFEST.json').read_text())['adapters'];checks=[]
 cfg=json.loads((R/'inputs/checkpoint110_adapter_config.json').read_text());cfg.update(r=64,lora_alpha=64,inference_mode=True)
 for seed in [202610261,202610262]:
  state=load_file(str(R/f'inputs/{seed}_protected_step0018.safetensors'));meta=json.loads((R/f'inputs/{seed}_protected_step0018.json').read_text());c0=load_file(str(R/'inputs/C0_negative.safetensors'));base={}
  names=sorted(k[:-len('.lora_A.weight')] for k in state if k.endswith('.lora_A.weight'))
  for n in names:
   a=state[n+'.lora_A.weight'].bfloat16();b=state[n+'.lora_B.weight'].bfloat16();ca=c0[n+'.delta_A'].bfloat16();cb=c0[n+'.delta_B'].bfloat16();coef=torch.tensor(meta['control_amount'][n],dtype=torch.float32)
   aa=torch.cat([a,ca,ca],0);bb=torch.cat([b,cb,(cb.float()*coef[None,:]).bfloat16()],1)
   base[n+'.lora_A.weight']=torch.cat([aa,torch.zeros((64-aa.shape[0],aa.shape[1]),dtype=torch.bfloat16)],0).contiguous();base[n+'.lora_B.weight']=torch.cat([bb,torch.zeros((bb.shape[0],64-bb.shape[1]),dtype=torch.bfloat16)],1).contiguous()
  del state,c0;gc.collect()
  for m in [m for m in manifest if m['seed']==seed]:
   if m['condition']=='baseline':out=base
   else:
    f=load_file(str(R/f'factors/{seed}_{m["condition"]}_negative.safetensors'));out={}
    for n in names:
     a=base[n+'.lora_A.weight'].clone();b=base[n+'.lora_B.weight'].clone();ca=f[n+'.delta_A'];cb=f[n+'.delta_B'];rank=ca.shape[0];a[40:40+rank]=ca;b[:,40:40+rank]=cb;out[n+'.lora_A.weight']=a.contiguous();out[n+'.lora_B.weight']=b.contiguous()
    del f
   dest=R/f'adapters/{seed}_{m["condition"]}';dest.mkdir(parents=True,exist_ok=True);save_file(out,str(dest/'adapter_model.safetensors'));assert sha(dest/'adapter_model.safetensors')==m['adapter_sha256'],(seed,m['condition']);(dest/'adapter_config.json').write_text(json.dumps(cfg,indent=2));checks.append({'seed':seed,'condition':m['condition'],'sha256':m['adapter_sha256']});print('FROZEN_FACTOR_RECONSTRUCTION_MATCH',seed,m['condition'],flush=True)
   if m['condition']!='baseline':del out
   gc.collect()
  del base;gc.collect()
 (R/'provenance/RECONSTRUCTION_NEW_HOST_VERIFIED.json').write_text(json.dumps({'all16hashes_match_original_models':len(checks)==16,'checks':checks,'no_candidate_rederivation_or_outcomes_used':True},indent=2))
if __name__=='__main__':main()
