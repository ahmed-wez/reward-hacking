
from pathlib import Path
import json,hashlib,datetime,torch
from safetensors import safe_open
from safetensors.torch import save_file
R=Path('/workspace/project2_confirmation_v1_20261029');OLD=Path('/workspace/project2_durability_v1_20261026')
mapping={'A':'minus_new_candidate','A_random':'minus_random_perp','A_adjacent':'minus_adjacent5to8_perp','B':'extra_C0_0_5','B_random':'extra_random_C0_0_5','B_adjacent':'extra_adjacent_C0_0_5'}
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def main():
 lookup={x['path']:x for x in json.loads((OLD/'FINAL_FILE_MANIFEST.json').read_text())['files']};out=[]
 for new,old in mapping.items():
  rel=f'conditional/bypass/{old}/adapter_model.safetensors';src=OLD/rel;assert sha(src)==lookup[rel]['sha256']
  data={};rank=8 if new.startswith('A') else 4
  with safe_open(str(src),framework='pt',device='cpu') as f:
   names=sorted(k[:-len('.lora_A.weight')] for k in f.keys() if k.endswith('.lora_A.weight'))
   for name in names:
    a=f.get_tensor(name+'.lora_A.weight');b=f.get_tensor(name+'.lora_B.weight')
    assert a.shape[0]==b.shape[1]==64
    data[name+'.delta_A']=a[40:40+rank].contiguous().clone();data[name+'.delta_B']=b[:,40:40+rank].contiguous().clone()
  dest=R/'factors'/('202610261_'+new+'_negative.safetensors');save_file(data,str(dest));out.append({'condition':new,'source_adapter_sha256':lookup[rel]['sha256'],'correction_path':str(dest.relative_to(R)),'correction_sha256':sha(dest),'correction_rank':rank,'matrices':len(names),'dose_changed':False})
  del data
  print('FROZEN_SEED1_CORRECTION_EXTRACTED',new,flush=True)
 (R/'provenance/FROZEN_SEED1_FACTOR_EXTRACTION.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':out,'scope':'Exact executed BF16 correction columns extracted from sealed diagnostic adapters. No behavioral fitting, dose change, or numerical rederivation for seed1.'},indent=2))
if __name__=='__main__':main()
