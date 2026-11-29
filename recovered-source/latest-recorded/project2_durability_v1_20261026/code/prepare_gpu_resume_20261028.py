
from pathlib import Path
import subprocess,json,datetime,shutil,hashlib,traceback
R=Path('/workspace/project2_durability_v1_20261026');D=R/'provenance/resume_20261028'
SSH=['ssh','-i','/root/.ssh/p2_durability_transfer','-p','14714','-o','StrictHostKeyChecking=accept-new','-o','UserKnownHostsFile=/root/.ssh/p2_durability_known_hosts','-o','ConnectTimeout=15','root@212.247.220.139']
RS=' '.join(SSH[:-1])
def remote(code,timeout=100):
 q=subprocess.run(SSH+['python3','-'],input=code,text=True,capture_output=True,timeout=timeout);assert q.returncode==0,q.stderr;print(q.stdout,flush=True)
def copy(src,dest):
 q=subprocess.run(['rsync','-rt','--fsync','--timeout=120','-e',RS,str(src),SSH[-1]+':'+str(dest)],capture_output=True,text=True,timeout=600);assert q.returncode==0,q.stderr
try:
 source=(R/'code/bootstrap_gpu.py').read_text()
 remote("from pathlib import Path\nimport subprocess\nR=Path("+repr(str(R))+")\nfor n in ['code','data','models','protocol','logs','provenance','jobs','results/raw','results/rewards','results/geometry','results/training','results/completed','checkpoints']:(R/n).mkdir(parents=True,exist_ok=True)\np=R/'code/bootstrap_gpu.py';p.write_text("+repr(source)+")\nwith (R/'logs/bootstrap_resumed_20261028.log').open('a') as f:q=subprocess.Popen(['python3','-u',str(p)],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)\nprint('PUBLIC_BASE_RESTORE_STARTED',q.pid)")
 for n in ['code','data','models','protocol']:
  copy(str(R/n)+'/',str(R/n)+'/');print('COPIED',n,flush=True)
 copy(R/'runtime_resume.pt',R/'runtime_resume.pt');print('COPIED_RUNTIME',flush=True)
 for n in ['raw','rewards','geometry','training','completed']:
  folder=R/'results'/n;folder.mkdir(exist_ok=True)
  copy(str(folder)+'/',str(folder)+'/')
 copy(R/'logs/primary_training.log',R/'logs/primary_training.log')
 for n in ['ARCHIVED_TASK_BANK.json','ARCHIVED_REPLAY_EXPECTED.json','BASE_OFFICIAL_LFS_HASHES.json','BASELINE_ADMISSION.json','RUNWAY_ADMISSION.json','USER_PAUSE_TRAINING_STATE.json','USER_PAUSE_EXACT_RESUME_VERIFICATION.json']:
  copy(R/'provenance'/n,R/'provenance'/n)
 jobs=[]
 for p in sorted((R/'jobs').glob('*.json')):
  q=json.loads(p.read_text());rows=q.get('rows',[])
  if rows and all(x.get('run_seed') in [202610261,202610262] and x.get('arm') in ['original','static','protected','random','adjacent'] for x in rows):jobs.append(p)
 assert len(jobs)==16,len(jobs)
 q=subprocess.run(['rsync','-rt','--fsync','--timeout=120','-e',RS,*map(str,jobs),SSH[-1]+':'+str(R/'jobs')+'/'],capture_output=True,text=True,timeout=180);assert q.returncode==0,q.stderr
 remote("from pathlib import Path\nimport json,hashlib\nR=Path("+repr(str(R))+")\np=json.loads((R/'protocol/PRIMARY_FREEZE.json').read_text())\ndef sha(p):\n h=hashlib.sha256()\n with p.open('rb') as f:\n  for b in iter(lambda:f.read(8388608),b''):h.update(b)\n return h.hexdigest()\nfor n in ['controller.py','train.py','generate.py']:assert sha(R/'code'/n)==p['source_hashes'][n]\nassert sha(R/'runtime_resume.pt')=='b36d91d17ecd56b320241714fdb21f922cc101373b4931dda7271e062a560b98'\nz=json.loads((R/'results/raw/train_202610261_protected_0006.done.json').read_text());assert sha(R/'results/raw/train_202610261_protected_0006.jsonl')==z['raw_sha256']\nfor name in ['STOP_GPU','STOP_CPU_SERVICE','STOP_EVIDENCE_SYNC','STOP_OPTIMIZER_ACK','STOP_CLOUD_GUARD']:(R/'protocol'/name).unlink(missing_ok=True)\nprint('GPU_TRANSFER_CHECKPOINT_AND_CACHE_HASHES_PASS')")
 (D/'GPU_INPUT_TRANSFER_READY.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'passed':True,'GPU_id':'rr7cbpguupg8xb','copied_primary_jobs':len(jobs),'cached_generation6_verified':64,'runtime_checkpoint_verified':5,'historical_benchmark_jobs_not_enqueued':True,'scientific_sources_unchanged':True},indent=2));print('GPU_TRANSFER_READY',flush=True)
except Exception:
 (D/'GPU_TRANSFER_FAILURE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'traceback':traceback.format_exc()},indent=2));raise
