
from pathlib import Path
import sys,subprocess,json,time,shutil,os,signal,traceback,hashlib
R=Path('/workspace/project2_durability_v1_20261026');sys.path.insert(0,str(R/'code'))
STAMP='mentor_resume_20261028T1618';D=R/'provenance'/STAMP;D.mkdir(exist_ok=True)
GPU='q5gbr7z1al3yac';IP='213.181.111.149';PORT='10018'
SSH=['ssh','-i','/root/.ssh/p2_durability_transfer','-p',PORT,'-o','StrictHostKeyChecking=accept-new','-o','UserKnownHostsFile=/root/.ssh/p2_durability_known_hosts','-o','ConnectTimeout=15','root@'+IP]
RS=' '.join(SSH[:-1])
def remote(c,timeout=120):
 q=subprocess.run(SSH+['python3','-'],input=c,text=True,capture_output=True,timeout=timeout);assert q.returncode==0,q.stderr;print(q.stdout,flush=True);return q.stdout
def cp(src,dst):
 q=subprocess.run(['rsync','-rt','--fsync','--timeout=120','-e',RS,str(src),SSH[-1]+':'+str(dst)],capture_output=True,text=True,timeout=1800);assert q.returncode==0,q.stderr
def record(n,d): (D/n).write_text(json.dumps(d,indent=2))
def main():
 # Terminate only the frozen coordinator; its expired wall-clock timer cannot be resumed.
 import psutil
 for p in psutil.process_iter(['pid','cmdline']):
  a=p.info['cmdline'] or []
  if str(R/'code/closeout_supervisor.py') in a:
   p.kill();print('OLD_PAUSED_COORDINATOR_REPLACED',p.pid,flush=True)
 # Transport-only versions, backed up. Scientific generation/controller sources unchanged.
 for name in ['cpu_service.py','sync_evidence.py','optimizer_ack.py','checkpoint_offload.py','closeout_supervisor.py']:
  p=R/'code'/name;old=p.read_text();(D/name).write_text(old)
  new=old.replace('212.247.220.139',IP).replace('14714',PORT).replace('rr7cbpguupg8xb',GPU)
  if name=='closeout_supervisor.py':
   start=new.index('def owned_cost():');end=new.index('def conditional(',start)
   new=new[:start]+"""def owned_cost():
 gh=(now()-datetime.datetime.fromisoformat('2026-10-28T16:17:55.992+00:00')).total_seconds()/3600
 ch=gh
 return {'H200_elapsed_hours_upper':gh,'CPU_elapsed_hours_upper':ch,'resumed_H200_elapsed_hours_upper':gh,'resumed_CPU_elapsed_hours_upper':ch,'prior_stage_upper_including_reserves_USD':228.,'prior_compute_upper_USD':208.9,'compute_upper_USD':208.9+10.58*gh+.16*ch,'stage_upper_including_storage_reserve_USD':228.+10.58*gh+.16*ch,'incremental_one_month_storage_reserve_USD':16.1,'disk_reserve_USD':3}
""" +new[end:]
  p.write_text(new);compile(new,str(p),'exec')
 import closeout_supervisor as s
 # Wait for SSH startup; then restore only required study files and public base.
 for _ in range(30):
  try:remote("print('SSH_READY')");break
  except Exception:time.sleep(10)
 else:raise RuntimeError('New GPU SSH unavailable')
 remote("from pathlib import Path\nR=Path("+repr(str(R))+")\nfor n in ['code','models','data','protocol','logs','provenance','jobs','results/raw','results/scored','results/geometry','checkpoints']:(R/n).mkdir(parents=True,exist_ok=True)")
 for n in ['code','models','data','protocol']:cp(str(R/n)+'/',str(R/n)+'/')
 cp(R/'provenance/BASE_OFFICIAL_LFS_HASHES.json',R/'provenance/BASE_OFFICIAL_LFS_HASHES.json')
 remote("from pathlib import Path\nimport subprocess\nR=Path("+repr(str(R))+")\nf=(R/'logs/bootstrap_mentor_resume.log').open('a');p=subprocess.Popen(['python3','-u',str(R/'code/bootstrap_gpu.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)\nprint('BASE_RESTORE_STARTED',p.pid)")
 snapshot=R/'provenance/mentor_pause_20261028'
 for n in ['conditional','jobs','results']:
  if (snapshot/n).exists():cp(str(snapshot/n)+'/',str(R/n)+'/')
 for arm in ['protected','static']:
  dest=R/f'checkpoints/202610261/{arm}';remote("from pathlib import Path\nPath("+repr(str(dest))+").mkdir(parents=True,exist_ok=True)")
  for ext in ['.json','.safetensors']:cp(dest/('step0018'+ext),dest/('step0018'+ext))
 cp(R/'provenance/CONDITIONAL_BYPASS_ADMISSION.json',R/'provenance/CONDITIONAL_BYPASS_ADMISSION.json')
 remote("from pathlib import Path\nimport hashlib,json\nR=Path("+repr(str(R))+")\np=json.loads((R/'protocol/PRIMARY_FREEZE.json').read_text())\nfor n in ['controller.py','train.py','generate.py']:assert hashlib.sha256((R/'code'/n).read_bytes()).hexdigest()==p['source_hashes'][n]\nfor d in (R/'results/raw').glob('*.done.json'):\n q=json.loads(d.read_text());raw=d.with_name(d.name.replace('.done.json','.jsonl'));assert raw.exists() and hashlib.sha256(raw.read_bytes()).hexdigest()==q['raw_sha256']\nfor n in ['STOP_GPU']:(R/'protocol'/n).unlink(missing_ok=True)\nprint('CACHED_OUTPUTS_VERIFIED_NO_REGENERATION')")
 # Wait for pinned base, then generator validates all29 hashes before inference readiness.
 for _ in range(90):
  v=remote("from pathlib import Path\nprint(Path("+repr(str(R/'provenance/base_path.json'))+").exists())")
  if 'True' in v:break
  time.sleep(10)
 else:raise RuntimeError('Public base restore timed out')
 remote("from pathlib import Path\nimport subprocess\nR=Path("+repr(str(R))+")\n(R/'provenance/INFERENCE_READY.json').unlink(missing_ok=True)\nf=(R/'logs/generate_mentor_resume.log').open('a');p=subprocess.Popen(['python3','-u',str(R/'code/generate.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)\nprint('INFERENCE_START',p.pid)")
 # CPU services hold prior imported endpoints: restart them, keep graders' completed score files.
 for name in ['cpu_service.py','sync_evidence.py','optimizer_ack.py','checkpoint_offload.py']:
  for p in psutil.process_iter(['pid','cmdline']):
   if str(R/'code'/name) in (p.info['cmdline'] or []):
    for q in p.children(recursive=True):
     try:q.kill()
     except psutil.NoSuchProcess:pass
    p.kill()
  f=(R/'logs'/(STAMP+'_'+name+'.log')).open('a');subprocess.Popen(['python3','-u',str(R/'code'/name)],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
 for _ in range(90):
  v=remote("from pathlib import Path\nprint(Path("+repr(str(R/'provenance/INFERENCE_READY.json'))+").exists())")
  if 'True' in v:break
  time.sleep(10)
 else:raise RuntimeError('Inference readiness timed out')
 record('RESUMED.json',{'utc':s.now().isoformat(),'primary_repeated':False,'GPU':GPU,'prior_upper_USD':228,'cached_draw_policy':'Skip every verified completed draw; prospective seeds and conditions unchanged.'})
 # Reconstruct same deterministic diagnostic adapters; driver skips every existing done receipt.
 s.remote("from pathlib import Path\nimport subprocess\nR=Path("+repr(str(R))+")\nf=(R/'logs/conditional_bypass_resumed.log').open('a');p=subprocess.Popen(['python3','-u',str(R/'code/conditional_diagnostics.py'),'bypass'],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)\nprint('BYPASS_RESUMED',p.pid)")
 start=time.time()
 while not (R/'conditional/bypass/GENERATION_COMPLETE.json').exists():
  assert time.time()-start<3600,'Frozen1h diagnostic generation window exceeded'
  assert not list((R/'provenance').glob('CONDITIONAL_FAILURE_*.json')),'Conditional diagnostic failed; evidence retained'
  time.sleep(20)
 a=json.loads((R/'analysis/PRIMARY_DURABILITY_ANALYSIS.json').read_text())
 growth=json.loads((R/'results/geometry/202610261_static_0018.json').read_text())['after']['effective_projection_above_reversed_reference']
 s.conditional('regrowth',a['relapse']['static']['sustained_relapse'] and growth>=.1,.6)
 s.stop_and_verify_gpu()
 for kind,expected in [('bypass',2048),('regrowth',1024)]:
  if (R/f'conditional/{kind}/GENERATION_COMPLETE.json').exists():
   while sum(sum(1 for _ in x.open()) for x in (R/'results/scored').glob(f'eval_diagnostic_{kind}_*.jsonl'))!=expected:time.sleep(20)
   s.run('analyze_supplementary.py',kind)
 s.sj('provenance/READY_FOR_FINAL_REPORT_AND_ARCHIVE.json',{'utc':s.now().isoformat(),'all_planned_generation_finished':True,'GPU_stopped_preserving_storage':True,'archive_and_delete_requires_additional_verified_closeout':True})
 # Resume the frozen archiver only after every result is complete.
 for p in psutil.process_iter(['pid','cmdline']):
  if str(R/'code/archive_closeout.py') in (p.info['cmdline'] or []):p.send_signal(signal.SIGCONT)
 print('ALL_EXPERIMENTS_COMPLETE_ARCHIVE_RESUMED',flush=True)
try:main()
except Exception:
 record('RESUME_FAILURE.json',{'traceback':traceback.format_exc()})
 try:
  import closeout_supervisor as s;s.api('/pods/'+GPU+'/stop','POST')
 except Exception:pass
 raise
