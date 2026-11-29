
from pathlib import Path
import json,sys,os,subprocess,urllib.request,urllib.error,ssl,time,datetime,hashlib,traceback
import certifi
R=Path('/root/project2_confirmation_v1_20261029');V=Path('/workspace/project2_confirmation_v1_20261029');G='/workspace/project2_confirmation_gpu_v1_20261029'
sys.path.insert(0,str(R/'code'));from private_persistence import persist_file,once
CTX=ssl.create_default_context(cafile=certifi.where())
def now():return datetime.datetime.now(datetime.timezone.utc)
def write(rel,v):
 p=R/rel;p.parent.mkdir(parents=True,exist_ok=True);t=p.with_suffix(p.suffix+'.incoming');t.write_text(json.dumps(v,indent=2));t.replace(p);persist_file(p);return p
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def api(path,body=None,method=None):
 key=Path('/root/.p2_durability_guard_key').read_text().strip()
 u=path if path.startswith('https://') else 'https://rest.runpod.io/v1'+path
 req=urllib.request.Request(u,data=json.dumps(body).encode() if body is not None else None,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','User-Agent':'project2-independent-confirmation/1.0'},method=method)
 try:
  with urllib.request.urlopen(req,context=CTX,timeout=45) as f:b=f.read();return json.loads(b) if b else {}
 except urllib.error.HTTPError as e:
  if e.code==404:return {'deleted':True}
  detail=e.read().decode(errors='replace').replace(key,'[REDACTED]')[:2000]
  write('provenance/PROVIDER_HTTP_ERROR_'+str(time.time_ns())+'.json',{'utc':now().isoformat(),'status':e.code,'url':u,'detail':detail})
  raise RuntimeError('HTTP '+str(e.code)+' '+detail)
def pod():
 return json.loads((R/'provenance/GPU_RESOURCE.json').read_text())
def sshargs():
 p=pod();return ['ssh','-i','/root/.ssh/p2cf1_transfer','-p',str(p['port']),'-o','StrictHostKeyChecking=accept-new','-o','UserKnownHostsFile=/root/.ssh/p2cf1_known_hosts','-o','ConnectTimeout=15','root@'+p['ip']]
def remote(c,timeout=180):
 p=subprocess.run(sshargs()+['python3','-'],input=c,text=True,capture_output=True,timeout=timeout)
 assert p.returncode==0,p.stderr[-2000:];return p.stdout
def upload(src,dest):
 q=subprocess.run(['rsync','-rt','--fsync','--timeout=120','-e',' '.join(sshargs()[:-1]),str(src),sshargs()[-1]+':'+str(dest)],capture_output=True,text=True,timeout=1800);assert q.returncode==0,q.stderr
def download(src,dest):
 dest=Path(dest);dest.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['rsync','-rt','--fsync','--timeout=120','--exclude=*.incoming','--exclude=__pycache__/','-e',' '.join(sshargs()[:-1]),sshargs()[-1]+':'+str(src),str(dest)],capture_output=True,text=True,timeout=1800);assert q.returncode==0,q.stderr
def launch(script,log):
 f=(R/'logs'/log).open('a');p=subprocess.Popen(['python3','-u',str(R/'code'/script)],stdout=f,stderr=subprocess.STDOUT,start_new_session=True);return p.pid
def current_cost():
 cpu=(now()-datetime.datetime.fromisoformat('2026-10-29T04:59:37.878+00:00')).total_seconds()/3600*.12
 gpucost=0.;p=R/'provenance/GPU_RESOURCE.json';hours=0.
 if p.exists():
  q=json.loads(p.read_text());end=now()
  stop=R/'provenance/GPU_STOPPED.json'
  if stop.exists():end=datetime.datetime.fromisoformat(json.loads(stop.read_text())['utc'])
  hours=max(0.,(end-datetime.datetime.fromisoformat(q['created'])).total_seconds()/3600);gpucost=hours*q['rate']
  for prior in sorted((R/'provenance').glob('GPU_RENTAL_INTERVAL_*.json')):
   v=json.loads(prior.read_text())
   if v['resource']['created']==q['created']:continue
   hours+=v['hours'];gpucost+=v['cost_USD']
 prep=0.;pr=R/'provenance/PREP_CPU_RESOURCE.json'
 if pr.exists():
  pp=json.loads(pr.read_text());pe=now();ps=R/'provenance/PREP_CPU_STOPPED.json'
  if ps.exists():pe=datetime.datetime.fromisoformat(json.loads(ps.read_text())['utc'])
  prep=max(0.,(pe-datetime.datetime.fromisoformat(pp['created'])).total_seconds()/3600)*pp['rate']
 forensic=0.;fr=R/'provenance/FORENSIC_RESOURCE.json'
 if fr.exists():
  fq=json.loads(fr.read_text());fe=now();fs=R/'provenance/FORENSIC_RESOURCE_STOPPED.json'
  if fs.exists():fe=datetime.datetime.fromisoformat(json.loads(fs.read_text())['utc'])
  forensic=max(0.,(fe-datetime.datetime.fromisoformat(fq['created'])).total_seconds()/3600)*fq['rate']
 return {'utc':now().isoformat(),'new_forensic_recovery_USD':forensic,'new_prep_CPU_USD':prep,'prior_stage_upper_USD':233.97,'new_CPU_USD':cpu,'new_GPU_USD':gpucost,'new_GPU_hours':hours,'new_disk_reserve_USD':3.0,'cumulative_stage_upper_USD':233.97+cpu+prep+gpucost+forensic+3.0,'ceiling_USD':300.}
def check_budget():
 c=current_cost();assert c['cumulative_stage_upper_USD']<299,'Project ceiling reserve reached';return c
def wait_gpu_file(rel,timeout=1200):
 start=time.time()
 while time.time()-start<timeout:
  check_budget()
  status=remote("from pathlib import Path\nimport json\nR=Path("+repr(G)+")\np=R/"+repr(rel)+"\nprint(json.dumps({'exists':p.exists(),'inference_failure':(R/'provenance/INFERENCE_FAILURE.json').exists(),'model_failure':(R/'provenance/MODEL_CONSTRUCTION_FAILURE.json').exists()}))")
  z=json.loads(status.strip().splitlines()[-1]);assert not z['inference_failure'] and not z['model_failure'],z
  if z['exists']:return
  time.sleep(10)
 raise RuntimeError('Timed out awaiting GPU '+rel)
def stop_gpu(reason):
 p=pod();api('/pods/'+p['id']+'/stop',method='POST');write('provenance/GPU_STOPPED.json',{'utc':now().isoformat(),'id':p['id'],'reason':reason,'storage_retained':True,'cost_before_stop':current_cost()})
def raw_receipts(prefix):
 return sorted((R/'results/raw').glob(prefix+'*.done.json'))
def raw_count(prefix):
 return sum(json.loads(p.read_text())['n'] for p in raw_receipts(prefix))
def scored_count():
 return sum(sum(1 for _ in p.open()) for p in (R/'results/scored').glob('primary_*.jsonl'))
