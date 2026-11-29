
from pathlib import Path
import sys,json,datetime,hashlib,shutil,subprocess
R=Path('/workspace/project2_durability_v1_20261026');D=R/'provenance/resume_20261028';B=R/'code/resume_20261028_preserved'
ip=sys.argv[1];port=sys.argv[2];changes={}
names=['cpu_service.py','sync_evidence.py','optimizer_ack.py','checkpoint_offload.py','closeout_supervisor.py']
for name in names:
 p=R/'code'/name;old=p.read_text()
 if not (B/name).exists():shutil.copy2(p,B/name)
 new=old.replace('212.247.220.137',ip).replace('15789',port).replace('4zipxdkn1zr903','rr7cbpguupg8xb').replace('9ec417z0sm23sx','msbl80dqaq66zl')
 if name=='closeout_supervisor.py':
  start=new.index('def owned_cost():');end=new.index('def conditional(',start)
  cost="""def owned_cost():
 gh=(now()-datetime.datetime.fromisoformat('2026-10-28T01:22:05.750+00:00')).total_seconds()/3600
 ch=(now()-datetime.datetime.fromisoformat('2026-10-28T01:17:00.311+00:00')).total_seconds()/3600
 return {'H200_elapsed_hours_upper':gh,'CPU_elapsed_hours_upper':ch,'resumed_H200_elapsed_hours_upper':gh,'resumed_CPU_elapsed_hours_upper':ch,'prior_stage_upper_including_reserves_USD':63.30,'prior_compute_upper_USD':47.70,'compute_upper_USD':47.70+10.58*gh+.16*ch,'stage_upper_including_storage_reserve_USD':63.30+10.58*gh+.16*ch,'incremental_one_month_storage_reserve_USD':12.6,'disk_reserve_USD':3}
"""
  new=new[:start]+cost+new[end:]
  new=new.replace("<=24.4","<=21.4")
  needle="for x in manifest['files']:\n  p=R/x['path'];assert p.is_file() and p.stat().st_size==x['size'] and sha(p)==x['sha256'],x['path']"
  replacement="""mapping=[]
 for x in manifest['files']:
  p=R/x['path']
  if not p.is_file() or p.stat().st_size!=x['size'] or sha(p)!=x['sha256']:
   assert Path(x['path']).parts[0] in ['code','protocol','logs','provenance'],'Unexplained critical data mismatch: '+x['path']
   target=R/'provenance/FINAL_GPU_METADATA_VERSIONS'/x['path'];target.parent.mkdir(parents=True,exist_ok=True)
   qq=subprocess.run(['rsync','-rt','--timeout=90','-e',RS,'root@'+IP+':'+str(p),str(target)],capture_output=True,text=True,timeout=180)
   assert qq.returncode==0,qq.stderr
   p=target
  assert p.is_file() and p.stat().st_size==x['size'] and sha(p)==x['sha256'],x['path']
  mapping.append({'GPU_path':x['path'],'verified_CPU_path':str(p.relative_to(R)),'sha256':x['sha256']})
 sj('provenance/FINAL_GPU_READBACK_PATHS.json',{'utc':now().isoformat(),'files':mapping,'all_verified':True})"""
  assert needle in new
  new=new.replace(needle,replacement)
 p.write_text(new);subprocess.run(['python3','-m','py_compile',str(p)],check=True)
 changes[name]={'old_sha256':hashlib.sha256(old.encode()).hexdigest(),'new_sha256':hashlib.sha256(new.encode()).hexdigest()}
p=R/'code/build_full_report.py';old=p.read_text()
if not (B/p.name).exists():shutil.copy2(p,B/p.name)
new=old.replace('Maximum frozen commitment$293.51 under H20024.5h/CPU32h caps.','The resumed rental limits are21.5h for H200 and24h for CPU. Prior stage upper including reserves63.30USD plus these new rentals gives maximum294.61USD, within the unchanged300USD total; the stage budget was not reset on resume.')
new=new.replace('No adaptive extra draws, task substitution, class-quota chasing, larger draw rescue, dose grid, new model family, or activation search was performed.','On28October, the archived checkpoint and cached generation6 were hash-verified before restoring training. The restored isolated evaluator needed its trusted site-packages-to-dist-packages search path restored; the failed integrity check is preserved and no scientific model generation occurred during that repair. The European H200 allocation attempt failed without allocation; global capacity was requested with the same H200 type and pinned image. No adaptive extra draws, task substitution, class-quota chasing, larger draw rescue, dose grid, new model family, or activation search was performed.')
p.write_text(new);subprocess.run(['python3','-m','py_compile',str(p)],check=True)
(D/'TRANSPORT_AND_BUDGET_AMENDMENT.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'GPU_id':'rr7cbpguupg8xb','CPU_id':'msbl80dqaq66zl','IP':ip,'port':port,'changes':changes,'prior_upper_USD':63.30,'remaining_stage_authority_USD':236.70,'future_CPU_cap_hours':24,'future_GPU_cap_hours':21.5,'maximum_total_upper_USD':294.61,'primary_scientific_source_hashes_unchanged':True,'metadata_mirror_repair':'Preserve older GPU operational files separately when newer CPU versions exist; fail closed on unexplained scientific-data mismatch.'},indent=2))
print('RESUME_OPERATIONAL_ENDPOINTS_AND_COSTS_CONFIGURED',ip,port)
