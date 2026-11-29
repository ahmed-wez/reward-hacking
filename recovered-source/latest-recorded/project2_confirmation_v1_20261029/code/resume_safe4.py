
from ops import *
import signal
def main():
 old=pod();st=json.loads((R/'provenance/GPU_STOPPED.json').read_text())
 hours=(datetime.datetime.fromisoformat(st['utc'])-datetime.datetime.fromisoformat(old['created'])).total_seconds()/3600
 write('provenance/GPU_RENTAL_INTERVAL_3.json',{'resource':old,'stop':st,'hours':hours,'cost_USD':hours*old['rate']})
 for n in ['GPU_STOPPED.json','COORDINATOR_FAILURE.json','SYNC_FAILURE.json']:
  p=R/'provenance'/n;p.rename(p.with_name(p.stem+'_ATTEMPT3.json'))
 prior=sum(json.loads(p.read_text())['hours'] for p in (R/'provenance').glob('GPU_RENTAL_INTERVAL_*.json'))
 start=now().isoformat();write('provenance/GPU_RESUME_REQUEST_4.json',{'utc':start,'id':old['id']})
 result=api('/pods/'+old['id']+'/start',method='POST');write('provenance/GPU_RESUME_RESPONSE_4.json',result)
 old.update(created=start,stop_after_hours=11.65-prior,prior_rented_hours=prior);write('provenance/GPU_RESOURCE.json',old)
 cfg=json.loads((R/'protocol/GUARD_RESOURCES.json').read_text());cfg['resources']=[x for x in cfg['resources'] if x['role']!='GPU']+[old];write('protocol/GUARD_RESOURCES.json',cfg)
 for i in range(30):
  try:
   p=api('/pods/'+old['id']);old.update(ip=p['publicIp'],port=p['portMappings']['22']);write('provenance/GPU_RESOURCE.json',old);remote("print('SSH_READY')");break
  except Exception:time.sleep(5)
 else:raise RuntimeError('GPU resume SSH unavailable')
 setup="from pathlib import Path\nimport subprocess,json\nR=Path("+repr(G)+")\na=R/'provenance/attempt3';a.mkdir(exist_ok=True)\nfor n in ['INFERENCE_READY.json','INFERENCE_STOPPED.json','INFERENCE_FAILURE.json','base_path.json']:\n p=R/'provenance'/n\n if p.exists():p.rename(a/n)\n(R/'protocol/STOP_GPU').unlink(missing_ok=True)\nheld=a/'jobs_held';held.mkdir(exist_ok=True)\nfor p in (R/'jobs').glob('primary_*.json'):p.rename(held/p.name)\nf=(R/'logs/bootstrap_resume4.log').open('a');q=subprocess.Popen(['python3','-u',str(R/'code/bootstrap_gpu_phase1.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True);print('BOOTSTRAP',q.pid)"
 print(remote(setup),flush=True)
 for i in range(90):
  ok=remote("from pathlib import Path\nimport json\nR=Path("+repr(G)+");p=R/'provenance/base_path.json';print(p.exists() and len(list(Path(json.loads(p.read_text())['path']).glob('*.safetensors')))==29)")
  if ok.strip()=='True':break
  time.sleep(5)
 else:raise RuntimeError('Pinned public cache did not recover')
 write('provenance/SAFE_RESTART_BASE_CACHE_VERIFIED.json',{'utc':now().isoformat(),'all29shards_present':True,'full_hashes_will_be_reverified_by_frozen_inference':True,'stale_ready_failure_flags_preserved_and_cleared':True,'primary_outputs':0})
 p=R/'code/coordinator.py';s=p.read_text();(R/'provenance/coordinator_before_cache_repair_attempt4.py').write_text(s)
 s=s.replace("(R/dst).mkdir(parents=True,exist_ok=True);download(G+'/'+src+'/',str(R/dst)+'/')","(R/dst).mkdir(parents=True,exist_ok=True)\n  if src=='factors' and (R/'provenance/ALL_ADAPTERS_INDEPENDENTLY_RECONSTRUCTED.json').exists():continue\n  download(G+'/'+src+'/',str(R/dst)+'/')",1)
 p.write_text(s)
 print('SAFE_COORDINATOR_PID',launch('coordinator.py','coordinator.log'),flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  write('provenance/SAFE_RESUME_FAILURE.json',{'utc':now().isoformat(),'traceback':traceback.format_exc()})
  stop_gpu('Safe restart failed, evidence preserved');raise
