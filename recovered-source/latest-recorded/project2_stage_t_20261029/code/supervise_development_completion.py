from pathlib import Path
import sys,json,time,subprocess,traceback,os,datetime
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
from persistence_v2 import once,atomic
CPU='7d6qk51g5r2xly'
def checkpoint(status,detail):
 write('provenance/DEVELOPMENT_COMPLETION_CHECKPOINT.json',{'utc':now().isoformat(),'status':status,'detail':detail,'scientific_protocol_sha256':sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json'),'no_confirmation_or_training_launched':True,'cost':cost()})
 (R/'protocol/STOP_T2_GRADING').touch();persist_file(R/'protocol/STOP_T2_GRADING')
 time.sleep(8)
 # Stop the periodic writer before taking a final coherent manifest.
 (R/'protocol/STOP_PERSISTENCE_V2').touch()
 time.sleep(48)
 write('provenance/RESOURCE_STOPPED_'+CPU+'.json',{'utc':now().isoformat(),'id':CPU,'reason':'Development completion checkpoint; no idle CPU rental','timestamp_semantics':'stop requested after final hash-verified checkpoint; provider state must be independently verified','storage_retained':True})
 m=once()
 receipt={'utc':now().isoformat(),'status':status,'files':len(m['files']),'manifest_sha256':sha(V/'ENCRYPTED_MANIFEST.json'),'recovery_code_sha256':sha(V/'recover_stage_t.py'),'private_root':str(R),'stop_requested_CPU':CPU,'no_scientific_data_on_user_computer':True}
 atomic(V/'DEVELOPMENT_COMPLETION_RECEIPT.json',json.dumps(receipt,indent=2).encode())
 # Only the project-owned CPU is stopped. GPU controller independently shuts down GPU.
 api('/pods/'+CPU+'/stop',method='POST')
def main():
 started=time.time();jobs=json.loads((R/'data/T2_SCHEDULE_DEV.json').read_text())
 expected={x['job']:len(x['rows']) for x in jobs};assert sum(expected.values())==7680
 while time.time()-started<19*3600:
  failure=R/'provenance/T2_GRADING_FAILURE.json'
  if failure.exists():raise RuntimeError('Grading failure; completed evidence preserved: '+failure.read_text()[-1600:])
  done=R/'provenance/PHASE_development_GENERATION_COMPLETE.json'
  scored=[R/'results/scored'/(j+'.jsonl') for j in expected]
  if done.exists() and all(p.exists() for p in scored):
   for p in scored:assert sum(1 for _ in p.open())==expected[p.stem]
   before=sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json')
   z=subprocess.run([sys.executable,str(R/'code/analyze_t2.py'),'development'],stdout=(R/'logs/t2_development_analysis.log').open('w'),stderr=subprocess.STDOUT,timeout=3600)
   assert z.returncode==0,'Frozen development analysis failed; see saved log'
   assert sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json')==before
   checkpoint('DEVELOPMENT_ANALYZED_READY_FOR_REVIEW',{'scored_rows':7680,'analysis':'analysis/T2_DEVELOPMENT_ANALYSIS.json','analysis_sha256':sha(R/'analysis/T2_DEVELOPMENT_ANALYSIS.json'),'confirmation_requires_next_financial_and_scientific_admission':True})
   return
  # A stopped/failed GPU may have left partial immutable rows; preserve, never regenerate quota.
  for p in (R/'provenance').glob('PHASE_development_FAILURE_*.json'):
   raise RuntimeError('Development controller failure: '+p.name)
  time.sleep(45)
 raise RuntimeError('19-hour completion deadline reached')
if __name__=='__main__':
 try:main()
 except Exception:
  detail=traceback.format_exc()
  write('provenance/DEVELOPMENT_SUPERVISOR_FAILURE.json',{'utc':now().isoformat(),'traceback':detail})
  # Allow an active controller a short chance to save its final rows; stop its own GPU only.
  try:
   q=json.loads((R/'provenance/CURRENT_GPU_RESOURCE.json').read_text())
   if q.get('phase')=='development' and not (R/'provenance'/('RESOURCE_STOPPED_'+q['id']+'.json')).exists():stop(q['id'],'Development supervisor failure: retain private cache',delete=False)
  except Exception:pass
  checkpoint('DEVELOPMENT_INCOMPLETE_EVIDENCE_PRESERVED',detail)
