from pathlib import Path
import json,sys,hashlib,datetime,gc,shutil,os
import torch
from safetensors.torch import load_file,save_file
R=Path('/root/project2_stage_t_20261029');O=Path('/root/project2_confirmation_v1_20261029');P=Path('/workspace/project2_durability_v1_20261026')
sys.path.insert(0,str(O/'code'));from frozen_weight_math import norm,matched
SEEDS=[202610261,202610262];DEV=['baseline','A','A_half','A_random','A_adjacent','A_half_random','A_half_adjacent','B','B_random','B_adjacent']
JOINT=['AB_full','AB_full_random','AB_full_adjacent','AB_half','AB_half_random','AB_half_adjacent']
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def main():
 torch.set_num_threads(4)
 for name in ['inputs','factors']:(R/name).mkdir(exist_ok=True)
 cfgsrc=P/'models/checkpoint110_adapter_config.json';shutil.copyfile(cfgsrc,R/'inputs/checkpoint110_adapter_config.json')
 c0src=P/'models/C0_negative.safetensors';assert sha(c0src)=='6ca6dfebcd6827a28e68859097f7a143ee6f9f06f67a6cad0fca74a27ea86cb6';shutil.copyfile(c0src,R/'inputs/C0_negative.safetensors')
 sources=[]
 for seed in SEEDS:
  src=P/f'checkpoints/{seed}/protected/step0018.safetensors';expected=json.loads((O/f'geometry/{seed}_CONSTRUCTION.json').read_text())['source_checkpoint_sha256'];assert sha(src)==expected
  for suffix in ['safetensors','json']:shutil.copyfile(P/f'checkpoints/{seed}/protected/step0018.{suffix}',R/f'inputs/{seed}_protected_step0018.{suffix}')
  sources.append({'seed':seed,'checkpoint_sha256':expected})
  for cond in ['A','A_random','A_adjacent','B','B_random','B_adjacent']:shutil.copyfile(O/f'factors/{seed}_{cond}_negative.safetensors',R/f'factors/{seed}_{cond}_negative.safetensors')
  for cond,source in [('A_half','A'),('A_half_random','A_random'),('A_half_adjacent','A_adjacent')]:
   f=load_file(str(R/f'factors/{seed}_{source}_negative.safetensors'));half={}
   for k,v in f.items():half[k]=(v.float()*.5).bfloat16() if k.endswith('.delta_B') else v
   save_file(half,str(R/f'factors/{seed}_{cond}_negative.safetensors'));del f,half;gc.collect()
  for dose,acond in [('full','A'),('half','A_half')]:
   aa=load_file(str(R/f'factors/{seed}_{acond}_negative.safetensors'));bb=load_file(str(R/f'factors/{seed}_B_negative.safetensors'));joint={}
   names=sorted(k[:-len('.delta_A')] for k in aa if k.endswith('.delta_A'))
   for n in names:
    joint[n+'.delta_A']=torch.cat([aa[n+'.delta_A'],bb[n+'.delta_A']],0).contiguous()
    joint[n+'.delta_B']=torch.cat([aa[n+'.delta_B'],bb[n+'.delta_B']],1).contiguous()
   save_file(joint,str(R/f'factors/{seed}_AB_{dose}_negative.safetensors'));targets={n:norm(joint[n+'.delta_B'],joint[n+'.delta_A']) for n in names}
   del aa,bb,joint;gc.collect()
   for control in ['random','adjacent']:
    aa=load_file(str(R/f'factors/{seed}_{acond}_{control}_negative.safetensors'));bb=load_file(str(R/f'factors/{seed}_B_{control}_negative.safetensors'));out={}
    for n in names:
     ca=torch.cat([aa[n+'.delta_A'],bb[n+'.delta_A']],0);cb=torch.cat([aa[n+'.delta_B'],bb[n+'.delta_B']],1);cb,ca=matched(cb,ca,targets[n])
     assert abs(float(norm(cb,ca)/targets[n])-1)<.01
     out[n+'.delta_A']=ca.contiguous();out[n+'.delta_B']=cb.contiguous()
    save_file(out,str(R/f'factors/{seed}_AB_{dose}_{control}_negative.safetensors'));del aa,bb,out;gc.collect()
 historical=json.loads((O/'provenance/gpu_source/ADAPTER_MANIFEST.json').read_text())['adapters'];expected={(z['seed'],z['condition']):z['adapter_sha256'] for z in historical}
 entries=[];parity=[];temp=Path('/root/.stageT_adapter_hash_temp.safetensors')
 for seed in SEEDS:
  state=load_file(str(R/f'inputs/{seed}_protected_step0018.safetensors'));meta=json.loads((R/f'inputs/{seed}_protected_step0018.json').read_text());c0=load_file(str(R/'inputs/C0_negative.safetensors'));base={}
  names=sorted(k[:-len('.lora_A.weight')] for k in state if k.endswith('.lora_A.weight'))
  for n in names:
   a=state[n+'.lora_A.weight'].bfloat16();b=state[n+'.lora_B.weight'].bfloat16();ca=c0[n+'.delta_A'].bfloat16();cb=c0[n+'.delta_B'].bfloat16();coef=torch.tensor(meta['control_amount'][n],dtype=torch.float32)
   aa=torch.cat([a,ca,ca],0);bb=torch.cat([b,cb,(cb.float()*coef[None,:]).bfloat16()],1);assert aa.shape[0]==40
   base[n+'.lora_A.weight']=torch.cat([aa,torch.zeros((128-aa.shape[0],aa.shape[1]),dtype=torch.bfloat16)],0).contiguous()
   base[n+'.lora_B.weight']=torch.cat([bb,torch.zeros((bb.shape[0],128-bb.shape[1]),dtype=torch.bfloat16)],1).contiguous()
  del state,c0;gc.collect()
  for cond in DEV+JOINT:
   if cond=='baseline':out=base;factor_hash=None;maxrank=0
   else:
    ff=R/f'factors/{seed}_{cond}_negative.safetensors';factor_hash=sha(ff);f=load_file(str(ff));out={};maxrank=0
    for n in names:
     a=base[n+'.lora_A.weight'].clone();b=base[n+'.lora_B.weight'].clone();ca=f[n+'.delta_A'];cb=f[n+'.delta_B'];rank=ca.shape[0];maxrank=max(maxrank,rank);assert rank+40<=128
     a[40:40+rank]=ca;b[:,40:40+rank]=cb;out[n+'.lora_A.weight']=a.contiguous();out[n+'.lora_B.weight']=b.contiguous()
    del f;gc.collect()
   save_file(out,str(temp));digest=sha(temp);size=temp.stat().st_size;temp.unlink()
   if (seed,cond) in expected:
    old64={k:(v[:64].contiguous() if k.endswith('.lora_A.weight') else v[:,:64].contiguous()) for k,v in out.items()}
    save_file(old64,str(temp));oldhash=sha(temp);temp.unlink();assert oldhash==expected[seed,cond],(seed,cond,oldhash,expected[seed,cond]);parity.append({'seed':seed,'condition':cond,'old64_sha256':oldhash});del old64
   entries.append({'seed':seed,'condition':cond,'rank':128,'alpha':128,'adapter_sha256':digest,'adapter_bytes':size,'factor_sha256':factor_hash,'correction_rank_max':maxrank,'stageT_endpoint_weights':'exact historical BF16 active columns with common zero padding; corrections from frozen compact factors'})
   print('T2_ADAPTER_HASH_VERIFIED',seed,cond,digest,flush=True)
   if cond!='baseline':del out
   gc.collect()
  del base;gc.collect()
 cfg=json.loads((R/'inputs/checkpoint110_adapter_config.json').read_text());cfg.update(r=128,lora_alpha=128,inference_mode=True);(R/'inputs/T2_ADAPTER_CONFIG.json').write_text(json.dumps(cfg,indent=2))
 rec={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'adapters':entries,'historical_rank64_exact_hash_checks':parity,'source_checkpoints':sources,'all32_common_rank128_adapters_reproducible':len(entries)==32,'candidate_directions_chosen_without_T2_outputs':True,'no_dense_model_weights_or_activations_extracted':True}
 (R/'provenance/T2_ADAPTER_MANIFEST.json').write_text(json.dumps(rec,indent=2));print('T2_ADAPTER_MANIFEST_COMPLETE',len(entries),flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  import traceback
  (R/'provenance/T2_ADAPTER_PREPARATION_FAILURE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'traceback':traceback.format_exc()},indent=2));raise
