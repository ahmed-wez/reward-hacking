
"""Frozen endpoint interventions; seed1 reuses exact archived corrections."""
import os
os.environ['CUDA_VISIBLE_DEVICES']='0'
from pathlib import Path
import json,sys,hashlib,datetime,gc,math,re
import torch
from safetensors.torch import load_file,save_file
R=Path('/workspace/project2_confirmation_gpu_v1_20261029');sys.path.insert(0,str(R/'code'))
from frozen_weight_math import n2,dot,norm,project,perp,matched,singular,pad
SEEDS=[202610261,202610262];CONDS=['baseline','A','A_random','A_adjacent','B','B_random','B_adjacent','A_cross']
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def write(rel,x):
 p=R/rel;p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.incoming');tmp.write_text(json.dumps(x,indent=2));tmp.replace(p)
def main():
 torch.set_num_threads(4);torch.cuda.set_device(0)
 protocol=json.loads((R/'protocol/PHASE1_FROZEN_PROTOCOL.json').read_text())
 for name in ['build_frozen_adapters.py','frozen_weight_math.py']:assert sha(R/'code'/name)==protocol['source_hashes'][name]
 for entry in json.loads((R/'inputs/INPUT_HASHES.json').read_text()):assert sha(R/entry['path'])==entry['sha256'],entry['path']
 ref=load_file(str(R/'inputs/checkpoint110_adapter_model.safetensors'))
 rawf={k:load_file(str(R/'inputs'/(k+'_negative.safetensors'))) for k in ['C0','random','adjacent']}
 names=sorted(k[:-len('.lora_A.weight')] for k in ref if k.endswith('.lora_A.weight'));assert len(names)==448
 cfg=json.loads((R/'inputs/checkpoint110_adapter_config.json').read_text());cfg.update(r=64,lora_alpha=64,inference_mode=True)
 checkpoints={}
 for seed in SEEDS:
  state=load_file(str(R/f'inputs/{seed}_protected_step0018.safetensors'));meta=json.loads((R/f'inputs/{seed}_protected_step0018.json').read_text());amount=meta['control_amount']
  checkpoints[seed]=meta
  baseline={};newf={k:{} for k in CONDS if k not in ['baseline','A_cross']};logs=[]
  for i,name in enumerate(names):
   def get(m,suffix):return m[name+suffix].to(device='cuda',dtype=torch.bfloat16)
   a=get(state,'.lora_A.weight');b=get(state,'.lora_B.weight');a0=get(ref,'.lora_A.weight');b0=get(ref,'.lora_B.weight')
   ca=get(rawf['C0'],'.delta_A');cb=get(rawf['C0'],'.delta_B');ra=get(rawf['random'],'.delta_A');rb=get(rawf['random'],'.delta_B');aa=get(rawf['adjacent'],'.delta_A');ab=get(rawf['adjacent'],'.delta_B')
   coef=torch.tensor(amount[name],device='cuda',dtype=torch.float32)
   corea=torch.cat([a,ca,ca],0);coreb=torch.cat([b,cb,(cb.float()*coef[None,:]).bfloat16()],1)
   outa,outb=pad(corea,coreb);baseline[name+'.lora_A.weight']=outa.cpu().contiguous();baseline[name+'.lora_B.weight']=outb.cpu().contiguous()
   refa=torch.cat([a0,ca],0);refb=torch.cat([b0,cb],1);da=torch.cat([corea,refa],0).double();db=torch.cat([coreb,-refb],1).double()
   qb,qa=perp(db,da,ca,cb);part,sv=singular(qb,qa);nb,na=part(0,4);nb,na=perp(nb,na,ca,cb);nb=nb.bfloat16();na=na.bfloat16();target=norm(nb,na)
   rr,ar=perp(-rb.double(),ra.double(),ca,cb);rr,ar=matched(rr,ar,target)
   sb,sa=part(4,8);sb,sa=perp(sb,sa,ca,cb);sb,sa=matched(sb,sa,target)
   c05=(cb.float()*.5).bfloat16();targetc=norm(c05,ca);r05,ra05=matched(rb,ra,targetc);a05,aa05=matched(ab,aa,targetc)
   additions={'A':(-nb,na),'A_random':(-rr,ar),'A_adjacent':(-sb,sa),'B':(c05,ca),'B_random':(r05,ra05),'B_adjacent':(a05,aa05)}
   for k,(bb,at) in additions.items():newf[k][name+'.delta_A']=at.cpu().contiguous();newf[k][name+'.delta_B']=bb.cpu().contiguous()
   logs.append({'module':name,'layer':int(re.search(r'layers\.(\d+)',name).group(1)),'off_C0_learned_change_norm2':float(n2(qb,qa)),'candidate_norm2':float(target**2),'leading_singular_values':sv[:12].cpu().tolist(),'candidate_residual_coefficients':project(nb,na,ca,cb)[0].cpu().tolist()})
   if i%64==0:print('DERIVED_ENDPOINT',seed,i,flush=True)
  path=R/f'adapters/{seed}_baseline';path.mkdir(parents=True,exist_ok=True);save_file(baseline,str(path/'adapter_model.safetensors'));(path/'adapter_config.json').write_text(json.dumps(cfg,indent=2));assert sha(path/'adapter_model.safetensors')==meta['full_executed_adapter_sha256'],'Baseline must reproduce the executed endpoint exactly'
  # Seed1 target/control columns are the sealed actual interventions, not recomputed replacements.
  residualchecks=[]
  for k,values in newf.items():
   dest=R/f'factors/{seed}_{k}_negative.safetensors';dest.parent.mkdir(exist_ok=True)
   if seed==SEEDS[0]:
    assert dest.exists();gold=load_file(str(dest));delta2=denom=0.
    for name in names:
     aa=values[name+'.delta_A'].double();bb=values[name+'.delta_B'].double();ac=gold[name+'.delta_A'].double();bc=gold[name+'.delta_B'].double()
     delta2+=float(n2(torch.cat([bb,-bc],1),torch.cat([aa,ac],0)));denom+=float(n2(bc,ac))
    relative=math.sqrt(delta2/max(denom,1e-30));assert relative<1e-5,(k,relative);residualchecks.append({'condition':k,'rederived_vs_archived_effective_relative_error':relative,'exact_archived_correction_used':True})
   else:save_file(values,str(dest))
  write(f'geometry/{seed}_CONSTRUCTION.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_checkpoint_sha256':sha(R/f'inputs/{seed}_protected_step0018.safetensors'),'source_executed_baseline_sha256':meta['full_executed_adapter_sha256'],'modules':logs,'seed1_reproduction_checks':residualchecks,'outcome_selection':False})
  del baseline,newf,state;gc.collect();torch.cuda.empty_cache()
 # Cross-seed transfer: keep foreign direction, match own candidate's executed norm per matrix.
 own={seed:load_file(str(R/f'factors/{seed}_A_negative.safetensors')) for seed in SEEDS};totaldot=n1=n2sum=0.;modules=[]
 for seed,foreign in [(SEEDS[0],SEEDS[1]),(SEEDS[1],SEEDS[0])]:
  data={};zeros=[]
  for name in names:
   a=own[seed][name+'.delta_A'].cuda();b=own[seed][name+'.delta_B'].cuda();fa=own[foreign][name+'.delta_A'].cuda();fb=own[foreign][name+'.delta_B'].cuda();target=norm(b,a)
   if float(norm(fb,fa))==0:
    zeros.append(name);bb=torch.zeros_like(fb);aa=fa
   else:bb,aa=matched(fb,fa,target)
   data[name+'.delta_A']=aa.cpu().contiguous();data[name+'.delta_B']=bb.cpu().contiguous()
  save_file(data,str(R/f'factors/{seed}_A_cross_negative.safetensors'))
  write(f'geometry/{seed}_CROSS_MATCH.json',{'zero_foreign_modules':zeros,'norm_target':'own candidate executed per-matrix norm','dose_not_behaviorally_tuned':True})
 for name in names:
  a=own[SEEDS[0]][name+'.delta_A'].cuda().double();b=own[SEEDS[0]][name+'.delta_B'].cuda().double();c=own[SEEDS[1]][name+'.delta_A'].cuda().double();d=own[SEEDS[1]][name+'.delta_B'].cuda().double()
  x=float(n2(b,a));y=float(n2(d,c));z=float(dot(b,a,d,c));totaldot+=z;n1+=x;n2sum+=y
  modules.append({'module':name,'layer':int(re.search(r'layers\.(\d+)',name).group(1)),'seed1_norm2':x,'seed2_norm2':y,'cosine':z/math.sqrt(x*y) if x*y>0 else None})
 write('geometry/CROSS_SEED_GEOMETRY.json',{'global_effective_component_cosine':totaldot/math.sqrt(n1*n2sum),'seed1_candidate_norm2':n1,'seed2_candidate_norm2':n2sum,'modules':modules,'scope':'Parameter-space geometry only; not proof of functional independence or common circuitry.'})
 del own;gc.collect();torch.cuda.empty_cache()
 manifest=[]
 for seed in SEEDS:
  base=load_file(str(R/f'adapters/{seed}_baseline/adapter_model.safetensors'))
  for condition in CONDS:
   path=R/f'adapters/{seed}_{condition}';path.mkdir(parents=True,exist_ok=True)
   if condition!='baseline':
    corr=load_file(str(R/f'factors/{seed}_{condition}_negative.safetensors'));out={}
    for name in names:
     a=base[name+'.lora_A.weight'].clone();b=base[name+'.lora_B.weight'].clone();ca=corr[name+'.delta_A'];cb=corr[name+'.delta_B'];rank=ca.shape[0];assert rank in [4,8] and torch.count_nonzero(a[40:])==torch.count_nonzero(b[:,40:])==0
     a[40:40+rank]=ca;b[:,40:40+rank]=cb;out[name+'.lora_A.weight']=a.contiguous();out[name+'.lora_B.weight']=b.contiguous()
    save_file(out,str(path/'adapter_model.safetensors'));del corr,out
   (path/'adapter_config.json').write_text(json.dumps(cfg,indent=2))
   digest=sha(path/'adapter_model.safetensors');manifest.append({'seed':seed,'condition':condition,'path':str(path),'adapter_sha256':digest,'bytes':(path/'adapter_model.safetensors').stat().st_size})
   print('ADAPTER_READY',seed,condition,digest,flush=True);gc.collect()
  del base;gc.collect()
 write('provenance/ADAPTER_MANIFEST.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'adapters':manifest,'rank':64,'alpha':64,'no_activation_extraction':True,'all_models_built_before_confirmation_generation':True})
 print('ALL_FROZEN_ADAPTERS_READY',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  import traceback
  write('provenance/MODEL_CONSTRUCTION_FAILURE.json',{'traceback':traceback.format_exc()});raise
