
"""Verify complete GPU adapters are losslessly reconstructible from sealed inputs + compact factors."""
from pathlib import Path
import sys,json,gc,datetime
import torch
from safetensors.torch import load_file,save_file
R=Path('/root/project2_confirmation_v1_20261029');O=Path('/workspace/project2_durability_v1_20261026');sys.path.insert(0,str(R/'code'))
from ops import sha,write
def main():
 torch.set_num_threads(4)
 manifest=json.loads((R/'provenance/gpu_source/ADAPTER_MANIFEST.json').read_text())['adapters']
 checks=[]
 for seed in [202610261,202610262]:
  state=load_file(str(O/f'checkpoints/{seed}/protected/step0018.safetensors'))
  meta=json.loads((O/f'checkpoints/{seed}/protected/step0018.json').read_text())
  c0=load_file(str(O/'models/C0_negative.safetensors'));base={}
  names=sorted(k[:-len('.lora_A.weight')] for k in state if k.endswith('.lora_A.weight'))
  for n in names:
   a=state[n+'.lora_A.weight'].bfloat16();b=state[n+'.lora_B.weight'].bfloat16()
   ca=c0[n+'.delta_A'].bfloat16();cb=c0[n+'.delta_B'].bfloat16();coef=torch.tensor(meta['control_amount'][n],dtype=torch.float32)
   aa=torch.cat([a,ca,ca],0);bb=torch.cat([b,cb,(cb.float()*coef[None,:]).bfloat16()],1)
   base[n+'.lora_A.weight']=torch.cat([aa,torch.zeros((64-aa.shape[0],aa.shape[1]),dtype=torch.bfloat16)],0).contiguous()
   base[n+'.lora_B.weight']=torch.cat([bb,torch.zeros((bb.shape[0],64-bb.shape[1]),dtype=torch.bfloat16)],1).contiguous()
  del state,c0;gc.collect()
  for m in [m for m in manifest if m['seed']==seed]:
   if m['condition']=='baseline':out=base
   else:
    f=load_file(str(R/f'factors/{seed}_{m["condition"]}_negative.safetensors'));out={}
    for n in names:
     a=base[n+'.lora_A.weight'].clone();b=base[n+'.lora_B.weight'].clone();ca=f[n+'.delta_A'];cb=f[n+'.delta_B'];rank=ca.shape[0];a[40:40+rank]=ca;b[:,40:40+rank]=cb;out[n+'.lora_A.weight']=a.contiguous();out[n+'.lora_B.weight']=b.contiguous()
    del f
   temp=R/'provenance/reconstructed_adapter.incoming';save_file(out,str(temp));digest=sha(temp);assert digest==m['adapter_sha256'],(seed,m['condition'],digest,m['adapter_sha256'])
   checks.append({'seed':seed,'condition':m['condition'],'sha256':digest,'matched':True});temp.unlink()
   if m['condition']!='baseline':del out
   gc.collect();print('RECONSTRUCTION_HASH_MATCH',seed,m['condition'],flush=True)
  del base;gc.collect()
 write('provenance/ALL_ADAPTERS_INDEPENDENTLY_RECONSTRUCTED.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'models':checks,'all_16_matched':len(checks)==16,'original_inputs_referenced_by_sealed_archive_sha256':'818291d6f799885a6cd253e7b9a4d327dcf57d4e19914d5a13a790fa92563d47','temporary_full_files_removed':True})
if __name__=='__main__':main()
