
from ops import *
from prepare_cpu_control import args as prep_args,cmd as prep_cmd
def prep_get(src,dest):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
 for i in range(4):
  p=subprocess.run(['rsync','-rt','--timeout=120','-e',' '.join(prep_args()[:-1]),prep_args()[-1]+':'+src,str(dest)+'/'],capture_output=True,text=True,timeout=1800)
  if p.returncode==0:return
  time.sleep(3)
 raise RuntimeError(p.stderr)
def main():
 while True:
  q=json.loads(prep_cmd("from pathlib import Path;import json;R=Path("+repr(G)+");print(json.dumps({'done':(R/'provenance/CPU_PREPARATION_COMPLETE.json').exists(),'fail':(R/'provenance/CPU_PREPARATION_FAILURE.json').exists()}))"))
  assert not q['fail'],'CPU weight preparation failed'
  if q['done']:break
  print('WAITING_FOR_CHEAP_CPU_VERIFICATION',now().isoformat(),flush=True);time.sleep(30)
 for src,dst in [('provenance','provenance/prep_cpu_source'),('logs','provenance/prep_cpu_logs')]:prep_get(G+'/'+src+'/',R/dst)
 proof=json.loads((R/'provenance/prep_cpu_source/CPU_PREPARATION_COMPLETE.json').read_text());assert proof['all16_frozen_models_byte_identical'] and len(proof['base_shards_verified'])==29
 prep=json.loads((R/'provenance/PREP_CPU_RESOURCE.json').read_text());api('/pods/'+prep['id']+'/stop',method='POST');write('provenance/PREP_CPU_STOPPED.json',{'utc':now().isoformat(),'id':prep['id'],'reason':'All official public weights and16 frozen adapters verified before GPU rental','rate':prep['rate']})
 # Seal the completed prior GPU rental interval before switching resource identity.
 old=pod();st=json.loads((R/'provenance/GPU_STOPPED.json').read_text())
 hours=(datetime.datetime.fromisoformat(st['utc'])-datetime.datetime.fromisoformat(old['created'])).total_seconds()/3600
 write('provenance/GPU_RENTAL_INTERVAL_4.json',{'resource':old,'stop':st,'hours':hours,'cost_USD':hours*old['rate']})
 body=json.loads((R/'provenance/PORTABLE_GPU_CREATION_REQUEST.json').read_text())['body'];body.update(name='project2-phase1-confirmation-verified-usnc-h200-20261029',networkVolumeId=prep['networkVolumeId'],dataCenterIds=['US-NC-1'])
 existing=[p for p in api('/pods') if p.get('name')==body['name']];assert len(existing)<=1
 start=now().isoformat();write('provenance/VERIFIED_GPU_CREATION_REQUEST.json',{'utc':start,'body':body})
 p=existing[0] if existing else api('/pods',body,'POST');write('provenance/VERIFIED_GPU_CREATION_RESPONSE.json',p)
 prior=sum(json.loads(p.read_text())['hours'] for p in (R/'provenance').glob('GPU_RENTAL_INTERVAL_*.json'))
 gpu={'id':p['id'],'created':start,'rate':p.get('costPerHr',5.29),'role':'GPU','stop_after_hours':11.10-prior,'networkVolumeId':prep['networkVolumeId'],'attempt':2,'prior_rented_hours':prior,'ip':p.get('publicIp'),'port':(p.get('portMappings') or {}).get('22')}
 write('provenance/GPU_RESOURCE.json',gpu)
 (R/'provenance/GPU_STOPPED.json').rename(R/'provenance/PORTABLE_CA_GPU_STOPPED.json')
 assert gpu['rate']<=5.29
 cfg=json.loads((R/'protocol/GUARD_RESOURCES.json').read_text());cfg['resources']=[x for x in cfg['resources'] if x['role']!='GPU']+[gpu];write('protocol/GUARD_RESOURCES.json',cfg)
 for i in range(60):
  try:
   p=api('/pods/'+gpu['id']);gpu.update(ip=p.get('publicIp'),port=(p.get('portMappings') or {}).get('22'));write('provenance/GPU_RESOURCE.json',gpu);assert gpu['ip'] and gpu['port'];remote("print('VERIFIED_GPU_SSH_READY')");break
  except Exception:time.sleep(5)
 else:raise RuntimeError('Verified inference GPU did not start')
 # No model construction/download on this GPU; inputs already byte-verified.
 remote("from pathlib import Path\nR=Path("+repr(G)+")\nassert (R/'provenance/CPU_PREPARATION_COMPLETE.json').exists()\n(R/'protocol/STOP_GPU').unlink(missing_ok=True)\nprint('ALL_VERIFIED_CACHES_REUSED')")
 for n in ['PORTABLE_SETUP_FAILURE.json','COORDINATOR_FAILURE.json','SYNC_FAILURE.json','SAFE_RESUME_FAILURE.json']:
  p=R/'provenance'/n
  if p.exists():p.rename(p.with_name(p.stem+'_RETIRED_BEFORE_VERIFIED_GPU.json'))
 write('provenance/VERIFIED_GPU_READY.json',{'utc':now().isoformat(),'no_new_directions_derived':True,'no_downloads_repeated':True,'CPU_proof_sha256':sha(R/'provenance/prep_cpu_source/CPU_PREPARATION_COMPLETE.json')})
 print('VERIFIED_GPU_ALLOCATED',json.dumps(gpu),flush=True)
 print('COORDINATOR_PID',launch('coordinator.py','coordinator.log'),flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  write('provenance/VERIFIED_GPU_CONTROLLER_FAILURE.json',{'utc':now().isoformat(),'traceback':traceback.format_exc()})
  try:
   if not (R/'provenance/GPU_STOPPED.json').exists():stop_gpu('Verified GPU controller failure: cache preserved')
  except Exception:pass
  raise
