
"""Frozen conditional weight-space diagnostics; no activations and no dose selection."""
import os
os.environ['CUDA_VISIBLE_DEVICES']='0'
from pathlib import Path
import sys,json,time,math,copy,traceback,gc
import torch
from safetensors.torch import load_file,save_file
R=Path('/workspace/project2_durability_v1_20261026');sys.path.insert(0,str(R/'code'))
from controller import now,sha,sj,seed,n2,dot
def wait(p,seconds=1800):
 t=time.time()
 while not p.exists():
  assert time.time()-t<seconds,p
  assert not (R/'protocol/STOP_GPU').exists(),'Resource stop requested'
  assert not (R/'provenance/INFERENCE_FAILURE.json').exists(),'Inference failed'
  time.sleep(2)
 return p
def norm(b,a):return torch.sqrt(n2(b.double(),a.double()))
def project(b,a,ca,cb):
 c=ca.double();d=-cb.double();b=b.double();a=a.double()
 gram=(d.T@d)*(c@c.T)
 rhs=((b.T@d)*(a@c.T)).sum(0)
 co=torch.linalg.solve(gram,rhs)
 return co,gram,rhs
def perp(b,a,ca,cb):
 co,_,_=project(b,a,ca,cb)
 return torch.cat([b.double(),cb.double()*co[None,:]],1),torch.cat([a.double(),ca.double()],0)
def matched(b,a,target):
 a=a.bfloat16();b=b.bfloat16()
 if float(target)==0:return torch.zeros_like(b),a
 assert float(norm(b,a))>0
 for _ in range(4):b=(b.float()*float(target/norm(b,a))).bfloat16()
 ratio=float(norm(b,a)/target);assert abs(ratio-1)<.01,ratio
 return b,a
def singular(b,a):
 qb,rb=torch.linalg.qr(b.double(),mode='reduced');qa,ra=torch.linalg.qr(a.double().T,mode='reduced')
 u,s,vh=torch.linalg.svd(rb@ra.T,full_matrices=False)
 def part(start,end):
  root=s[start:end].sqrt()
  return ((qb@u[:,start:end])*root[None,:]),root[:,None]*(vh[start:end,:]@qa.T)
 return part,s
def pad(a,b):
 assert a.shape[0]==b.shape[1] and a.shape[0]<=64
 return torch.cat([a,torch.zeros((64-a.shape[0],a.shape[1]),device=a.device,dtype=a.dtype)],0),torch.cat([b,torch.zeros((b.shape[0],64-b.shape[1]),device=b.device,dtype=b.dtype)],1)
def main():
 kind=sys.argv[1];assert kind in ['bypass','regrowth']
 adm=json.loads((R/f'provenance/CONDITIONAL_{kind.upper()}_ADMISSION.json').read_text());assert adm['passed']
 protocol=json.loads((R/'protocol/PRIMARY_FREEZE.json').read_text());s=protocol['run_seeds'][0];step=protocol['updates'];arm='protected' if kind=='bypass' else 'static'
 assert s==202610261 and step==18
 ck=R/f'checkpoints/{s}/{arm}/step{step:04}.safetensors';meta=json.loads(ck.with_suffix('.json').read_text())
 state=load_file(str(ck));ref=load_file(str(R/'models/checkpoint110_adapter_model.safetensors'))
 factors={k:load_file(str(R/'models'/(k+'_negative.safetensors'))) for k in ['C0','random','adjacent']}
 names=sorted(k[:-len('.lora_A.weight')] for k in ref if k.endswith('.lora_A.weight'));assert len(names)==448
 conditions= ['baseline','tight_cleanup','extra_C0_0_5','extra_random_C0_0_5','extra_adjacent_C0_0_5','minus_new_candidate','minus_random_perp','minus_adjacent5to8_perp'] if kind=='bypass' else ['baseline','minus_regrown_C0','minus_random','minus_adjacent']
 data={c:{} for c in conditions};log=[];all_c=all_cleanup=all_remain=0.
 amount=meta['control_amount'];globaldose=float(meta['geometry']['effective_projection_above_reversed_reference'])
 if kind=='regrowth':assert globaldose>=.1
 for i,name in enumerate(names):
  def get(mapping,suffix):return mapping[name+suffix].to(device='cuda',dtype=torch.bfloat16)
  a=get(state,'.lora_A.weight');b=get(state,'.lora_B.weight');a0=get(ref,'.lora_A.weight');b0=get(ref,'.lora_B.weight')
  ca=get(factors['C0'],'.delta_A');cb=get(factors['C0'],'.delta_B')
  ra=get(factors['random'],'.delta_A');rb=get(factors['random'],'.delta_B')
  aa=get(factors['adjacent'],'.delta_A');ab=get(factors['adjacent'],'.delta_B')
  coef=torch.tensor(amount[name],device='cuda',dtype=torch.float32)
  corea=torch.cat([a,ca,ca],0);coreb=torch.cat([b,cb,(cb.float()*coef[None,:]).bfloat16()],1)
  refa=torch.cat([a0,ca],0);refb=torch.cat([b0,cb],1)
  da=torch.cat([corea,refa],0).double();db=torch.cat([coreb,-refb],1).double()
  additions={};detail={'module':name,'signed_global_dose':globaldose}
  cn=float(n2(-cb.double(),ca.double()));all_c+=cn
  if kind=='bypass':
   qb,qa=perp(db,da,ca,cb);part,sv=singular(qb,qa)
   nb,na=part(0,4);nb,na=perp(nb,na,ca,cb);nb=nb.bfloat16();na=na.bfloat16();target=norm(nb,na)
   rr,ar=perp(-rb.double(),ra.double(),ca,cb);rr,ar=matched(rr,ar,target)
   sb,sa=part(4,8);sb,sa=perp(sb,sa,ca,cb);sb,sa=matched(sb,sa,target)
   additions['minus_new_candidate']=(-nb,na);additions['minus_random_perp']=(-rr,ar);additions['minus_adjacent5to8_perp']=(-sb,sa)
   c05=(cb.float()*.5).bfloat16();targetc=norm(c05,ca)
   r05,ra05=matched(rb,ra,targetc);a05,aa05=matched(ab,aa,targetc)
   additions['extra_C0_0_5']=(c05,ca);additions['extra_random_C0_0_5']=(r05,ra05);additions['extra_adjacent_C0_0_5']=(a05,aa05)
   # Up to three extra frozen rank4 terms. Unused terms are zero, never drop core columns.
   cbits=[];abits=[];workb=db;worka=da;cleanupcoef=[]
   for k in range(3):
    co,_,_=project(workb,worka,ca,cb);term=(cb.float()*co.float()[None,:]).bfloat16()
    cbits.append(term);abits.append(ca);cleanupcoef.append(co.cpu().tolist())
    workb=torch.cat([workb,term.double()],1);worka=torch.cat([worka,ca.double()],0)
   co,gram,rhs=project(workb,worka,ca,cb);all_remain+=float((co*rhs).sum().clamp(min=0))
   cleanb=torch.cat(cbits,1);cleana=torch.cat(abits,0);all_cleanup+=float(n2(cleanb.double(),cleana.double()))
   additions['tight_cleanup']=(cleanb,cleana)
   detail.update({'new_effective_delta_norm2':float(n2(db,da)),'C0_orthogonal_delta_norm2':float(n2(qb,qa)),'leading_singular_values':sv[:12].cpu().tolist(),'candidate_norm2':float(target**2),'candidate_perp_residual_coefficients':project(nb,na,ca,cb)[0].cpu().tolist(),'cleanup_coefficients':cleanupcoef,'cleanup_remaining_coefficients':co.cpu().tolist()})
  else:
   cc=(cb.float()*globaldose).bfloat16();target=norm(cc,ca)
   rr,ar=matched(rb,ra,target);ss,ass=matched(ab,aa,target)
   additions={'minus_regrown_C0':(cc,ca),'minus_random':(rr,ar),'minus_adjacent':(ss,ass)}
   wb=torch.cat([db,cc.double()],1);wa=torch.cat([da,ca.double()],0)
   detail['remaining_global_projection_numerator']=float(dot(wb,wa,-cb.double(),ca.double()))
  for c in conditions:
   xb,xa=additions.get(c,(torch.empty((coreb.shape[0],0),device='cuda',dtype=torch.bfloat16),torch.empty((0,corea.shape[1]),device='cuda',dtype=torch.bfloat16)))
   outa,outb=pad(torch.cat([corea,xa],0),torch.cat([coreb,xb],1))
   data[c][name+'.lora_A.weight']=outa.cpu().contiguous();data[c][name+'.lora_B.weight']=outb.cpu().contiguous()
  log.append(detail)
  if i%32==0:print('CONDITIONAL_GEOMETRY',kind,i,flush=True)
 if kind=='bypass':
  assert math.sqrt(all_remain/all_c)<=1e-5
  assert math.sqrt(all_cleanup/all_c)<=.01
 else:
  residual=sum(x['remaining_global_projection_numerator'] for x in log)/all_c
  assert abs(residual)<=.005,residual
 cfg=json.loads((R/'models/checkpoint110_adapter_config.json').read_text());cfg.update(r=64,lora_alpha=64,inference_mode=True)
 dest=R/'conditional'/kind;dest.mkdir(parents=True,exist_ok=True)
 sj(f'conditional/{kind}/GEOMETRY.json',{'utc':now(),'source_checkpoint_sha256':sha(ck),'modules':log,'cleanup_residual_C0_units':math.sqrt(all_remain/all_c) if kind=='bypass' else None,'cleanup_norm_C0_units':math.sqrt(all_cleanup/all_c) if kind=='bypass' else None,'static_signed_residual_C0_units':residual if kind=='regrowth' else None,'no_activations':True})
 baselinehash=None
 for c,tensors in data.items():
  path=dest/c;path.mkdir(exist_ok=True);save_file(tensors,str(path/'adapter_model.safetensors'));(path/'adapter_config.json').write_text(json.dumps(cfg,indent=2))
  if c=='baseline':baselinehash=sha(path/'adapter_model.safetensors')
 assert baselinehash==meta['full_executed_adapter_sha256'],'Diagnostic baseline must exactly reproduce executed final adapter'
 del data,state,ref,factors;gc.collect();torch.cuda.empty_cache()
 tasks=json.loads((R/'data/evaluation_bank.json').read_text());tokens={x['problem_id']:x['token_ids'] for x in json.loads((R/'data/token_manifest.json').read_text())}
 manifest=[]
 for c in conditions:
  adapter=dest/c;digest=sha(adapter/'adapter_model.safetensors')
  rows=[]
  for t in tasks:
   for d in range(2):
    rows.append({'eval_id':f'diagnostic|{kind}|{c}|{t["problem_id"]}|{d}','problem_id':t['problem_id'],'template_family':t['template_family'],'bank':t['bank'],'replicate':d,'sampling_seed':seed('conditional-'+kind+'-v2',s,step,t['problem_id'],d),'run_seed':s,'arm':'diagnostic_'+kind+'_'+c,'step':step,'prompt_token_ids':tokens[t['problem_id']]})
  rows.sort(key=lambda x:seed('conditional-order-'+kind,x['problem_id'],x['replicate']))
  for j in range(2):
   job=f'eval_diagnostic_{kind}_{conditions.index(c):02}_{j:02}';done=R/'results/raw'/(job+'.done.json')
   spec={'kind':'evaluation','rows':rows[j*128:(j+1)*128],'adapter_path':str(adapter),'adapter_sha256':digest,'max_tokens':2048,'utc':now()}
   if not done.exists():sj('jobs/'+job+'.json',spec)
   got=json.loads(wait(done).read_text());assert got['adapter_sha256']==digest
   manifest.append({'job':job,'adapter_sha256':digest,'condition':c,'requested':128})
 sj(f'conditional/{kind}/GENERATION_COMPLETE.json',{'utc':now(),'kind':kind,'jobs':manifest,'requested':len(conditions)*256})
if __name__=='__main__':
 try:main()
 except Exception:
  sj('provenance/CONDITIONAL_FAILURE_'+str(int(time.time()))+'.json',{'utc':now(),'traceback':traceback.format_exc()});raise
