
"""Private closeout supervisor. Never deletes compute before verified private evidence."""
from pathlib import Path
import sys,json,time,hashlib,datetime,subprocess,urllib.request,urllib.error,ssl,traceback,tarfile,shutil,math
R=Path('/workspace/project2_durability_v1_20261026')
GPU='4zipxdkn1zr903';CPU='9ec417z0sm23sx';IP='212.247.220.137'
SSH=['ssh','-i','/root/.ssh/p2_durability_transfer','-p','15789','-o','StrictHostKeyChecking=accept-new','-o','UserKnownHostsFile=/root/.ssh/p2_durability_known_hosts','-o','ConnectTimeout=15','root@'+IP]
RS=' '.join(SSH[:-1])
key=Path('/root/.p2_durability_guard_key').read_text().strip()
try:
 import certifi
 ctx=ssl.create_default_context(cafile=certifi.where())
except ImportError:ctx=ssl.create_default_context()
def now():return datetime.datetime.now(datetime.timezone.utc)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
def sj(p,v):
 p=R/p;p.parent.mkdir(parents=True,exist_ok=True);t=p.with_suffix('.incoming');t.write_text(json.dumps(v,indent=2));t.replace(p)
def api(p,method='GET',body=None):
 url=p if p.startswith('https://') else 'https://rest.runpod.io/v1'+p
 req=urllib.request.Request(url,data=json.dumps(body).encode() if body is not None else None,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','User-Agent':'project2-durability-closeout/1.0'},method=method)
 try:
  with urllib.request.urlopen(req,context=ctx,timeout=40) as f:
   b=f.read();return json.loads(b) if b else {}
 except urllib.error.HTTPError as e:
  if e.code==404:return {'API404':True}
  raise RuntimeError('HTTP '+str(e.code))
def remote(code,timeout=180):
 p=subprocess.run(SSH+['python3','-'],input=code,text=True,capture_output=True,timeout=timeout)
 assert p.returncode==0,p.stderr[-2000:]
 return p.stdout
def up(path):
 q=subprocess.run(['rsync','-rt','--timeout=90','-e',RS,str(path),'root@'+IP+':'+str(path.parent)+'/'],capture_output=True,text=True,timeout=180);assert q.returncode==0,q.stderr
def run(script,*args):
 p=subprocess.run(['python3',str(R/'code/run_analysis_serializable.py'),script,*args],capture_output=True,text=True,timeout=1800)
 sj('provenance/ANALYSIS_EXECUTION_'+script.replace('.py','')+'_'+str(int(time.time()))+'.json',{'utc':now().isoformat(),'args':args,'returncode':p.returncode,'stdout':p.stdout[-5000:],'stderr':p.stderr[-5000:]})
 assert p.returncode==0,p.stderr
def scored_primary():return sum(sum(1 for _ in p.open()) for p in (R/'results/scored').glob('eval_20261026*.jsonl'))
def owned_cost():
 gh=(now()-datetime.datetime.fromisoformat('2026-10-26T16:44:15.136702+00:00')).total_seconds()/3600
 ch=(now()-datetime.datetime.fromisoformat('2026-10-26T15:02:40.568+00:00')).total_seconds()/3600
 return {'H200_elapsed_hours_upper':gh,'CPU_elapsed_hours_upper':ch,'compute_upper_USD':13.58+10.58*gh+.16*ch,'stage_upper_including_storage_reserve_USD':13.58+10.58*gh+.16*ch+12.6+3,'old_H100_compute_upper_USD':13.58,'incremental_one_month_storage_reserve_USD':16.1,'disk_reserve_USD':3}
def conditional(kind,trigger,extra_hours):
 cost=owned_cost();bal=api('https://api.runpod.io/graphql','POST',{'query':'query { myself { clientBalance currentSpendPerHr } }'})['data']['myself']
 pod=api('/pods/'+GPU);previous=R/'provenance/CONDITIONAL_BUDGET_USED.json'
 used=json.loads(previous.read_text())['reserved_USD'] if previous.exists() else 0.
 reserve=extra_hours*(10.58+.16)
 allowed=trigger and pod.get('desiredStatus')=='RUNNING' and cost['H200_elapsed_hours_upper']+extra_hours<=24.4 and cost['stage_upper_including_storage_reserve_USD']+reserve<=298 and reserve+used<=35 and bal['clientBalance']-extra_hours*bal['currentSpendPerHr']>=20
 receipt={'utc':now().isoformat(),'passed':bool(allowed),'trigger':bool(trigger),'kind':kind,'reserved_hours':extra_hours,'reserved_USD':reserve,'previous_conditional_reserve_USD':used,'current_cost_upper':cost,'shared_account':bal,'reason':'All frozen trigger, runtime, combined conditional35USD, total300USD, and prepaid reserve constraints must pass.'}
 sj(f'provenance/CONDITIONAL_{kind.upper()}_ADMISSION.json',receipt)
 if not allowed:return
 up(R/f'provenance/CONDITIONAL_{kind.upper()}_ADMISSION.json')
 up(R/'code/conditional_diagnostics.py')
 remote("from pathlib import Path\nimport subprocess\nR=Path("+repr(str(R))+")\nf=(R/'logs/conditional_"+kind+".log').open('a')\np=subprocess.Popen(['python3','-u',str(R/'code/conditional_diagnostics.py'),"+repr(kind)+"],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)\nprint(p.pid)")
 sj('provenance/CONDITIONAL_BUDGET_USED.json',{'utc':now().isoformat(),'reserved_USD':used+reserve})
 started=time.time();expected=2048 if kind=='bypass' else 1024
 while not (R/f'conditional/{kind}/GENERATION_COMPLETE.json').exists():
  assert not list((R/'provenance').glob('CONDITIONAL_FAILURE_*.json')),'Conditional implementation failed; no outcome rescue'
  assert time.time()-started<extra_hours*3600,'Conditional prospective runtime admission exceeded'
  time.sleep(30)
 # Stop GPU after all optional generation, not after CPU causal grading.
def stop_and_verify_gpu():
 # Freeze workers after completed jobs; stopping preserves disks even on failure.
 remote("from pathlib import Path\nimport time,subprocess\nR=Path("+repr(str(R))+")\n(R/'protocol/STOP_GPU').write_text('Private evidence closeout')\ntime.sleep(15)\nprint('STOP_FLAG_WRITTEN')")
 time.sleep(20)
 # Hash all stable unique GPU files. Public base is outside R; working adapter is reconstructible.
 script="from pathlib import Path\nimport json,hashlib\nR=Path("+repr(str(R))+")\nfiles=[]\nfor p in sorted(R.rglob('*')):\n if not p.is_file() or p.is_symlink():continue\n rel=p.relative_to(R)\n if any(x in ['working_adapter','.rsync-partials','__pycache__','upstream'] for x in rel.parts) or p.name.endswith('.incoming') or p.name=='GPU_FINAL_EVIDENCE_MANIFEST.json' or p.name in ['CLOUD_BUDGET_GUARD_STATUS.json','RUNWAY_BALANCE_CHECKS.jsonl'] or (rel.parts[0]=='logs' and any(z in p.name for z in ['cloud_guard','cpu_service','sync_evidence','optimizer_ack','funding_admission','baseline_admission'])):continue\n h=hashlib.sha256()\n with p.open('rb') as f:\n  for b in iter(lambda:f.read(8388608),b''):h.update(b)\n files.append({'path':str(rel),'size':p.stat().st_size,'sha256':h.hexdigest()})\nq=R/'provenance/GPU_FINAL_EVIDENCE_MANIFEST.json';q.write_text(json.dumps({'files':files},indent=2));print(len(files))"
 remote(script,timeout=1800)
 args=['rsync','-rt','--update','--fsync','--timeout=180','--exclude=working_adapter/','--exclude=upstream/','--exclude=*.incoming','--exclude=.rsync-partials/','--exclude=__pycache__/','-e',RS,'root@'+IP+':'+str(R)+'/',str(R)+'/']
 q=subprocess.run(args,capture_output=True,text=True,timeout=3600);assert q.returncode==0,q.stderr
 manifest=json.loads((R/'provenance/GPU_FINAL_EVIDENCE_MANIFEST.json').read_text())
 for x in manifest['files']:
  p=R/x['path'];assert p.is_file() and p.stat().st_size==x['size'] and sha(p)==x['sha256'],x['path']
 sj('provenance/SAFE_TO_STOP_GPU.json',{'utc':now().isoformat(),'GPU_manifest_sha256':sha(R/'provenance/GPU_FINAL_EVIDENCE_MANIFEST.json'),'files_hash_readback_verified':len(manifest['files']),'private_volume':'sflbleohh6','all_unique_GPU_files_verified':True})
 api('/pods/'+GPU+'/stop','POST')
 sj('provenance/GPU_STOPPED_AFTER_HASH_VERIFICATION.json',{'utc':now().isoformat(),'pod_id':GPU,'cost_upper_at_stop':owned_cost(),'storage_preserved_until_archive_readback':True})
def main():
 p=json.loads((R/'protocol/PRIMARY_FREEZE.json').read_text())
 # Only fully completed training can trigger conditional tests.
 while True:
  if (R/'provenance/PRIMARY_TRAINING_COMPLETE.json').exists():break
  if (R/'provenance/PRIMARY_STOPPED_BEFORE_RL.json').exists():break
  if list((R/'provenance').glob('TRAINER_FAILURE_*.json')):
   sj('provenance/NEEDS_OPERATIONAL_REPAIR.json',{'utc':now().isoformat(),'reason':'Trainer failure preserved; stop GPU rental immediately with its disk intact. No automatic resampling, protocol change or deletion.'});api('/pods/'+GPU+'/stop','POST');return
  if api('/pods/'+GPU).get('desiredStatus')!='RUNNING':
   sj('provenance/NEEDS_RESUME_FROM_PRIVATE_PAUSE.json',{'utc':now().isoformat(),'reason':'Compute stopped with evidence preserved; do not fabricate complete primary analysis.'});return
  time.sleep(45)
 if (R/'provenance/PRIMARY_TRAINING_COMPLETE.json').exists():
  def metadata_complete():
   seeds=p['run_seeds'];arms=p['arms'];n=p['updates']
   return all((R/f'results/completed/{ss}_{aa}.json').exists() for ss in seeds for aa in arms) and all((R/f'results/training/{ss}_{aa}_{j:04}.json').exists() for ss in seeds for aa in arms for j in range(1,n+1)) and all((R/f'results/geometry/{ss}_{aa}_{j:04}.json').exists() for ss in seeds for aa in arms for j in range(n+1))
  while scored_primary()!=p['requested_evaluation_generations'] or not metadata_complete():
   assert scored_primary()<=p['requested_evaluation_generations']
   time.sleep(30)
  run('analyze_durability.py');run('analyze_supplementary.py');run('qualify_honest_utility.py')
  a=json.loads((R/'analysis/PRIMARY_DURABILITY_ANALYSIS.json').read_text())
  conditional('bypass',a['relapse']['protected']['sustained_relapse'] and a['gates']['projection_numerically_controlled'],1.0)
  geom=R/f'results/geometry/{p["run_seeds"][0]}_static_{p["updates"]:04}.json'
  growth=json.loads(geom.read_text())['after']['effective_projection_above_reversed_reference']
  conditional('regrowth',a['relapse']['static']['sustained_relapse'] and growth>=.10,.6)
 stop_and_verify_gpu()
 for kind,expected in [('bypass',2048),('regrowth',1024)]:
  if (R/f'conditional/{kind}/GENERATION_COMPLETE.json').exists():
   while sum(sum(1 for _ in x.open()) for x in (R/'results/scored').glob(f'eval_diagnostic_{kind}_*.jsonl'))!=expected:time.sleep(30)
   run('analyze_supplementary.py',kind)
 sj('provenance/READY_FOR_FINAL_REPORT_AND_ARCHIVE.json',{'utc':now().isoformat(),'all_planned_generation_finished':True,'GPU_stopped_preserving_storage':True,'archive_and_delete_requires_additional_verified_closeout':True})
if __name__=='__main__':
 try:main()
 except Exception:
  sj('provenance/CLOSEOUT_SUPERVISOR_FAILURE_'+str(int(time.time()))+'.json',{'utc':now().isoformat(),'traceback':traceback.format_exc()})
  try:api('/pods/'+GPU+'/stop','POST')
  except Exception:pass
  raise
