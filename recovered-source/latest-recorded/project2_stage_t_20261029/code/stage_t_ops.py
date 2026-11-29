from pathlib import Path
import requests,json,datetime,time,hashlib,subprocess,sys
R=Path('/root/project2_stage_t_20261029');V=Path('/workspace/project2_stage_t_20261029');G='/workspace/project2_stage_t_gpu_20261029'
sys.path.insert(0,str(R/'code'));from persistence_v2 import persist_file
def now():return datetime.datetime.now(datetime.timezone.utc)
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def write(rel,x):
 p=R/rel;p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.incoming');q.write_text(json.dumps(x,indent=2));q.replace(p);persist_file(p);return p
def api(path,body=None,method='GET'):
 key=Path('/root/.p2_stage_t_guard_key').read_text().strip();url=path if path.startswith('https://') else 'https://rest.runpod.io/v1'+path
 q=requests.request(method,url,headers={'Authorization':'Bearer '+key,'User-Agent':'project2-stage-t/1.0'},json=body,timeout=45)
 if q.status_code==404:return {'deleted':True}
 if not q.ok:
  detail=q.text.replace(key,'[REDACTED]')[:1600];write('provenance/PROVIDER_HTTP_FAILURE_'+str(time.time_ns())+'.json',{'utc':now().isoformat(),'status':q.status_code,'path':path,'detail':detail});raise RuntimeError('Provider HTTP '+str(q.status_code)+' '+detail)
 return q.json() if q.content else {}
def cost():
 reg=json.loads((R/'protocol/RESOURCE_REGISTRY.json').read_text());out=[];total=0.
 for q in reg['resources']:
  end=now();p=R/'provenance'/('RESOURCE_STOPPED_'+q['id']+'.json')
  if p.exists():end=datetime.datetime.fromisoformat(json.loads(p.read_text())['utc'])
  hours=max(0.,(end-datetime.datetime.fromisoformat(q['created_iso'])).total_seconds()/3600);charge=hours*q['rate'];total+=charge;out.append({'id':q['id'],'role':q['role'],'hours':hours,'rate':q['rate'],'cost_USD':charge,'stopped_receipt':p.exists()})
 return {'utc':now().isoformat(),'resources':out,'compute_USD':total,'storage_conservative_reserve_USD':8,'stageT_upper_USD':total+8,'new_stage_cap_USD':150,'prior_unspent_authority_not_combined_USD':47.17}
def budget():
 c=cost();assert c['stageT_upper_USD']<145,c;return c
def register(q):
 p=R/'protocol/RESOURCE_REGISTRY.json';x=json.loads(p.read_text());assert q['id'] not in [z['id'] for z in x['resources']];x['resources'].append(q);write('protocol/RESOURCE_REGISTRY.json',x)
def stop(id,reason,delete=False):
 api('/pods/'+id+'/stop',method='POST');write('provenance/RESOURCE_STOPPED_'+id+'.json',{'utc':now().isoformat(),'id':id,'reason':reason,'storage_retained':True})
 if delete:api('/pods/'+id,method='DELETE');assert api('/pods/'+id).get('deleted');write('provenance/RESOURCE_DELETED_'+id+'.json',{'utc':now().isoformat(),'id':id,'reason':reason})
def sshargs(q):
 return ['ssh','-i','/root/.ssh/stage_t_transfer','-p',str(q['port']),'-o','StrictHostKeyChecking=accept-new','-o','UserKnownHostsFile=/root/.ssh/stage_t_'+q['id']+'_known_hosts','-o','ConnectTimeout=15','-o','ServerAliveInterval=15','-o','ServerAliveCountMax=2','root@'+q['ip']]
def remote(q,code,timeout=180):
 p=subprocess.run(sshargs(q)+['python3','-'],input=code,text=True,capture_output=True,timeout=timeout);assert p.returncode==0,p.stderr[-1800:];return p.stdout
def upload(q,src,dest,timeout=1800):
 p=subprocess.run(['rsync','-rt','--fsync','--timeout=120','--exclude=*.incoming','--exclude=__pycache__/','-e',' '.join(sshargs(q)[:-1]),str(src),sshargs(q)[-1]+':'+str(dest)],capture_output=True,text=True,timeout=timeout);assert p.returncode==0,p.stderr[-1000:]
def download(q,src,dest,timeout=1800):
 Path(dest).mkdir(parents=True,exist_ok=True);p=subprocess.run(['rsync','-rt','--fsync','--timeout=120','--exclude=*.incoming','--exclude=__pycache__/','-e',' '.join(sshargs(q)[:-1]),sshargs(q)[-1]+':'+str(src),str(dest)],capture_output=True,text=True,timeout=timeout);assert p.returncode==0,p.stderr[-1000:]

# TRANSPORT_V2: retry only proven pre-connect failures for mutating remote commands.
_remote_impl=remote
_upload_impl=upload
_download_impl=download
def _transport_record(operation,attempt,error):
 write('provenance/TRANSPORT_RETRY_'+str(time.time_ns())+'.json',{'utc':now().isoformat(),'operation':operation,'attempt':attempt+1,'error_type':type(error).__name__,'error':str(error)[-1200:]})
def _preconnect(error):
 t=str(error).lower()
 return 'ssh: connect to host' in t or 'connection timed out during banner exchange' in t
def _ssh_transport(error):
 t=str(error).lower()
 return _preconnect(error) or ('connection' in t and ('reset' in t or 'closed' in t)) or 'broken pipe' in t or isinstance(error,subprocess.TimeoutExpired)
def remote(q,code,timeout=180):
 for attempt in range(4):
  try:return _remote_impl(q,code,timeout=timeout)
  except Exception as e:
   if not _preconnect(e) or attempt==3:raise
   _transport_record('remote_preconnect',attempt,e);time.sleep([1,3,7][attempt])
def remote_read(q,code,timeout=60):
 for attempt in range(4):
  try:return _remote_impl(q,code,timeout=timeout)
  except Exception as e:
   if not _ssh_transport(e) or attempt==3:raise
   _transport_record('read_only_remote',attempt,e);time.sleep([1,3,7][attempt])
def _transfer_retry(fn,args,kwargs):
 for attempt in range(4):
  try:return fn(*args,**kwargs)
  except Exception as e:
   if attempt==3:raise
   _transport_record(fn.__name__,attempt,e);time.sleep([1,3,7][attempt])
def upload(*args,**kwargs):return _transfer_retry(_upload_impl,args,kwargs)
def download(*args,**kwargs):return _transfer_retry(_download_impl,args,kwargs)
