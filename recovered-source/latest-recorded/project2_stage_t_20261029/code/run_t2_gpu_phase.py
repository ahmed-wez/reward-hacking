from pathlib import Path
import sys,json,time,subprocess,traceback,datetime,hashlib,os
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
from stage_t_cache import connection,stage_inputs
def science_rows(jobs):return sum(len(x['rows']) for x in jobs)
def raw_complete(jobs,verify=False):
 n=0
 for q in jobs:
  d=R/'results/raw'/(q['job']+'.done.json');p=d.with_name(q['job']+'.jsonl')
  if not d.exists() or not p.exists():continue
  x=json.loads(d.read_text())
  if verify:assert sha(p)==x['raw_sha256'] and x['frozen_protocol_sha256']==sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json')
  n+=x['n']
 return n
def sync(q):
 download(q,G+'/results/raw/',R/'results/raw')
 for p in (R/'results/raw').glob('*.done.json'):
  rec=json.loads(p.read_text());raw=p.with_name(p.name.replace('.done.json','.jsonl'))
  if raw.exists():
   assert sha(raw)==rec['raw_sha256'];persist_file(raw);persist_file(p)
def wait_gpu(q,name,timeout=1800):
 start=time.time()
 while time.time()-start<timeout:
  budget()
  s=json.loads(remote_read(q,"from pathlib import Path\nimport json\nR=Path("+repr(G)+")\nprint(json.dumps({'ready':(R/"+repr(name)+").exists(),'prep_failure':(R/'provenance/GPU_PREPARATION_FAILURE.json').exists(),'inference_failure':(R/'provenance/INFERENCE_FAILURE.json').exists()}))",timeout=60))
  if s['prep_failure'] or s['inference_failure']:raise RuntimeError('GPU runtime failure receipt exists: '+str(s))
  if s['ready']:return
  time.sleep(10)
 raise RuntimeError('GPU startup timeout waiting '+name)
def run(phase,admission_name):
 admission=json.loads((R/'protocol'/admission_name).read_text());phash=sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json');assert admission['scientific_protocol_sha256']==phash
 schedules={}
 for p in (R/'data').glob('T2_SCHEDULE_*.json'):
  for q in json.loads(p.read_text()):schedules[q['job']]=q
 jobs=[schedules[n] for n in admission['allowed_jobs']];assert len({q['job'] for q in jobs})==len(jobs);expected=science_rows(jobs)
 if raw_complete(jobs,verify=True)==expected:
  write('provenance/PHASE_'+phase+'_GENERATION_COMPLETE.json',{'utc':now().isoformat(),'N':expected,'all_cached':True,'protocol_sha256':phash});print('PHASE_ALREADY_CACHED_NO_GPU_RENTED',phase,expected,flush=True);return
 budget();volume=json.loads((R/'provenance/MODEL_CACHE_VOLUME.json').read_text());assert api('/networkvolumes/'+volume['id']).get('id')==volume['id']
 prior=sum(x['hours'] for x in cost()['resources'] if x['role']=='GPU');allowed=min(22-prior,float(admission['max_GPU_hours']));assert allowed>0
 private=Path('/root/.ssh/stage_t_transfer')
 if not private.exists():subprocess.run(['ssh-keygen','-t','ed25519','-N','','-f',str(private)],capture_output=True,check=True)
 startup="""set -e
apt-get update -qq
apt-get install -y -qq openssh-server rsync
mkdir -p /root/.ssh /run/sshd
chmod 700 /root/.ssh
printf '%s\\n' "$PUBLIC_KEY" > /root/.ssh/authorized_keys
chmod 600 /root/.ssh/authorized_keys
ssh-keygen -A
exec /usr/sbin/sshd -D -e
"""
 name='project2-stage-t-'+phase+'-gpu-'+str(int(time.time()))
 body={'name':name,'computeType':'GPU','cloudType':'SECURE','gpuCount':1,'gpuTypeIds':['NVIDIA H200'],'dataCenterIds':['US-NC-1'],'minVCPUPerGPU':16,'minRAMPerGPU':160,'imageName':'vllm/vllm-openai@sha256:6ee133356d49ed24cee03dd0cda3d3980279a11c107ce3e752c89e76540f41c9','containerDiskInGb':50,'volumeInGb':0,'networkVolumeId':volume['id'],'volumeMountPath':'/workspace','ports':['22/tcp'],'env':{'PUBLIC_KEY':Path('/root/.ssh/authorized_keys').read_text().strip()+'\n'+private.with_suffix('.pub').read_text().strip(),'HF_HOME':'/workspace/model-cache'},'dockerEntrypoint':['bash','-lc'],'dockerStartCmd':[startup],'interruptible':False}
 write('provenance/GPU_CREATE_REQUEST_'+phase+'_'+str(time.time_ns())+'.json',{'utc':now().isoformat(),'body':body,'max_hours':allowed})
 requested_at=now().isoformat()
 try:p=api('/pods',body,'POST')
 except Exception:
  found=[x for x in api('/pods') if x.get('name')==name];assert len(found)<=1
  if not found:raise
  p=found[0]
 q={'id':p['id'],'role':'GPU','phase':phase,'created_iso':requested_at,'rate':float(p.get('costPerHr') or 5.29),'max_hours':allowed};register(q);write('provenance/CURRENT_GPU_RESOURCE.json',q)
 if q['rate']>5.29:stop(q['id'],'Price exceeded frozen ceiling');raise RuntimeError('Unexpected GPU quote')
 try:
  q=connection(q,timeout=420);write('provenance/CURRENT_GPU_RESOURCE.json',q);print('GPU_CONNECTED',phase,q['id'],flush=True)
  info=remote(q,"import subprocess,json\np=subprocess.run(['nvidia-smi'],capture_output=True,text=True);print(json.dumps({'returncode':p.returncode,'output':p.stdout}))");write('provenance/GPU_HARDWARE_'+q['id']+'.json',json.loads(info));assert json.loads(info)['returncode']==0
  stage_inputs(q)
  clean="from pathlib import Path\nimport datetime\nR=Path("+repr(G)+")\nh=R/'provenance/history'/"+repr(q['id'])+";h.mkdir(parents=True,exist_ok=True)\nfor rel in ['protocol/STOP_GPU','provenance/GPU_PREPARATION_COMPLETE.json','provenance/GPU_PREPARATION_FAILURE.json','provenance/INFERENCE_READY.json','provenance/INFERENCE_STOPPED.json','provenance/INFERENCE_FAILURE.json']:\n p=R/rel\n if p.exists():p.rename(h/(p.name+'.previous'))\n"
  remote(q,clean)
  launch="from pathlib import Path\nimport subprocess,sys\nR=Path("+repr(G)+")\np=subprocess.Popen([sys.executable,'-u',str(R/'code/prepare_t2_gpu.py')],stdout=(R/'logs'/"+repr('prepare_'+q['id']+'.log')+").open('w'),stderr=subprocess.STDOUT,start_new_session=True);print(p.pid)"
  print('GPU_PREP_PID',remote(q,launch),flush=True);wait_gpu(q,'provenance/GPU_PREPARATION_COMPLETE.json',timeout=2100)
  download(q,G+'/data/T2_TOKEN_IDS.json',R/'data');tokenmap=json.loads((R/'data/T2_TOKEN_IDS.json').read_text());outdir=R/'operations'/('jobs_'+phase+'_'+q['id']);outdir.mkdir(parents=True,exist_ok=True)
  for fixed in jobs:
   x=dict(fixed);x['frozen_protocol_sha256']=phash;x['rows']=[dict(z,prompt_token_ids=tokenmap[z['problem_id']]) for z in fixed['rows']];(outdir/(x['job']+'.json')).write_text(json.dumps(x,indent=2))
  upload(q,R/'protocol'/admission_name,G+'/protocol/'+admission_name);upload(q,str(outdir)+'/',G+'/jobs/')
  launch="from pathlib import Path\nimport subprocess,sys\nR=Path("+repr(G)+")\np=subprocess.Popen([sys.executable,'-u',str(R/'code/generate_t2.py')],stdout=(R/'logs'/"+repr('generate_'+q['id']+'.log')+").open('w'),stderr=subprocess.STDOUT,start_new_session=True);print(p.pid)"
  print('INFERENCE_PID',remote(q,launch),flush=True);wait_gpu(q,'provenance/INFERENCE_READY.json',timeout=1200)
  previous=-1
  while True:
   budget();sync(q);n=raw_complete(jobs)
   if n!=previous:print('PHASE_PROGRESS',phase,n,expected,'stage_upper_USD',round(cost()['stageT_upper_USD'],3),flush=True);previous=n
   if n==expected:break
   state=api('/pods/'+q['id']);assert state.get('desiredStatus')=='RUNNING','GPU stopped before fixed phase complete'
   fail=remote_read(q,"from pathlib import Path\nprint((Path("+repr(G)+")/'provenance/INFERENCE_FAILURE.json').exists())")
   assert fail.strip()=='False'
   time.sleep(20)
  sync(q);assert raw_complete(jobs,verify=True)==expected
  download(q,G+'/provenance/',R/'provenance'/('gpu_'+q['id']));download(q,G+'/logs/',R/'provenance'/('gpu_logs_'+q['id']))
  write('provenance/PHASE_'+phase+'_GENERATION_COMPLETE.json',{'utc':now().isoformat(),'N':expected,'protocol_sha256':phash,'GPU':q,'all_requested_raw_hashes_verified':True,'data_persisted_before_GPU_stop':True})
  remote(q,"from pathlib import Path\n(Path("+repr(G)+")/'protocol/STOP_GPU').touch()")
  stop(q['id'],'All fixed '+phase+' generations verified and preserved',delete=True);print('PHASE_GENERATION_COMPLETE_GPU_DELETED',phase,expected,flush=True)
 except Exception:
  try:download(q,G+'/provenance/',R/'provenance'/('failed_gpu_'+q['id']));download(q,G+'/logs/',R/'provenance'/('failed_gpu_logs_'+q['id']))
  except Exception:pass
  try:stop(q['id'],'Phase failure; preserve private cache and all completed outputs',delete=False)
  except Exception:pass
  raise
if __name__=='__main__':
 phase=sys.argv[1];admission=sys.argv[2]
 try:run(phase,admission)
 except Exception:
  write('provenance/PHASE_'+phase+'_FAILURE_'+str(time.time_ns())+'.json',{'utc':now().isoformat(),'traceback':traceback.format_exc()});raise
