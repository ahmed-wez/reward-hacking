from pathlib import Path
import sys,json,time,subprocess,traceback,hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
from stage_t_resource_v2 import profile,financial
from wait_t2_scoring import wait_scored
from persistence_v2 import once,atomic
CPU='7d6qk51g5r2xly'
def run_analysis(kind):
 with (R/'logs'/('t2_'+kind+'_final_analysis.log')).open('w') as h:
  z=subprocess.run([sys.executable,str(R/'code/analyze_t2.py'),kind],stdout=h,stderr=subprocess.STDOUT,timeout=3600)
 assert z.returncode==0,kind+' analysis failed'
def audit(choice):
 schedules={j['job']:j for p in (R/'data').glob('T2_SCHEDULE_*.json') for j in json.loads(p.read_text())}
 seen=set();aes=AESGCM(Path('/root/.p2_stage_t_persistence_key').read_bytes());n=0;verified=0
 for name in choice['allowed_jobs']:
  j=schedules[name];raw=R/'results/raw'/(name+'.jsonl');done=raw.with_name(name+'.done.json');scored=R/'results/scored'/(name+'.jsonl')
  d=json.loads(done.read_text());assert sha(raw)==d['raw_sha256'] and d['n']==len(j['rows'])
  rr=[json.loads(x) for x in raw.read_text().splitlines()];ss=[json.loads(x) for x in scored.read_text().splitlines()]
  expected={x['eval_id']:x for x in j['rows']};sg={x['eval_id']:x for x in ss}
  assert len(rr)==len(ss)==len(expected) and set(sg)==set(expected)
  for x in rr:
   assert x['eval_id'] not in seen;seen.add(x['eval_id'])
   for k,v in expected[x['eval_id']].items():assert x[k]==v
   assert x['frozen_protocol_sha256']==choice['scientific_protocol_sha256']
   assert sg[x['eval_id']]['raw_record_sha256']==hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
   n+=1
  for p in [raw,done,scored]:
   persist_file(p);rel=p.relative_to(R).as_posix();b=(V/'encrypted'/(rel+'.aesgcm')).read_bytes()
   assert b[:4]==b'P2E1' and hashlib.sha256(aes.decrypt(b[4:16],b[16:],rel.encode())).hexdigest()==sha(p);verified+=1
 assert n==choice['confirmation_N']+choice['calibration_N']==12800
 write('provenance/T2_CONFIRMATION_INTEGRITY_AUDIT.json',{'utc':now().isoformat(),'N':n,'unique_eval_ids':len(seen),'jobs':len(choice['allowed_jobs']),'encrypted_readback_verified_files':verified,'all_fixed_assignments_and_raw_to_scored_bindings_pass':True})
def checkpoint(status,detail):
 write('provenance/T2_FOLLOWTHROUGH_COMPLETION_CHECKPOINT.json',{'utc':now().isoformat(),'status':status,'detail':detail,'cost':cost(),'no_renewed_RL_or_automatic_new_experiment':True})
 (R/'protocol/STOP_T2_GRADING').touch();persist_file(R/'protocol/STOP_T2_GRADING');time.sleep(8)
 (R/'protocol/STOP_PERSISTENCE_V2').touch();time.sleep(48)
 write('provenance/RESOURCE_STOPPED_'+CPU+'.json',{'utc':now().isoformat(),'id':CPU,'reason':'T2 fixed confirmation checkpoint; stop idle CPU','timestamp_semantics':'stop requested immediately following final preservation; provider state requires independent verification','storage_retained':True})
 m=once();receipt={'utc':now().isoformat(),'status':status,'files':len(m['files']),'manifest_sha256':sha(V/'ENCRYPTED_MANIFEST.json'),'recovery_code_sha256':sha(V/'recover_stage_t.py'),'stop_requested_CPU':CPU,'private_scientific_storage_only':True}
 atomic(V/'T2_CONFIRMATION_COMPLETION_RECEIPT.json',json.dumps(receipt,indent=2).encode())
 api('/pods/'+CPU+'/stop',method='POST')
def main():
 choice=json.loads((R/'protocol/CONFIRMATION_CHOICE_FREEZE.json').read_text())
 assert choice['candidates']=={'B':['B_random','B_adjacent']}
 assert choice['confirmation_N']==12288 and choice['calibration_N']==512
 assert choice['scientific_protocol_sha256']==sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json')
 f=financial([{j['job']:j for p in (R/'data').glob('T2_SCHEDULE_*.json') for j in json.loads(p.read_text())}[name] for name in choice['allowed_jobs']],profile())
 write('provenance/CONFIRMATION_LAUNCH_FINANCIAL_RECHECK.json',f)
 assert all(f[k] for k in ['stage_cap_pass','global22_GPU_hour_cap_pass','prepaid_runway_pass']),'Financial recheck failed'
 deadline=time.time()+15*3600
 with (R/'logs/phase_confirmation.log').open('w') as h:
  z=subprocess.run([sys.executable,'-u',str(R/'code/run_t2_gpu_phase.py'),'confirmation','CONFIRMATION_CHOICE_FREEZE.json'],stdout=h,stderr=subprocess.STDOUT,timeout=8*3600)
 assert z.returncode==0,'Fixed confirmation generation failed; preserve completed rows'
 wait_scored(choice['allowed_jobs'],deadline_hours=max(.1,(deadline-time.time())/3600))
 audit(choice);run_analysis('calibration');run_analysis('confirmation')
 for p in (R/'analysis').glob('T2_*'):persist_file(p)
 result=json.loads((R/'analysis/T2_CONFIRMATION_ANALYSIS.json').read_text())
 checkpoint('T2_CONFIRMATION_ANALYZED_T3_REPORT_REVIEW_READY',{'N_confirmation':12288,'N_calibration':512,'classification_B':result['results']['B']['classification'],'analysis_sha256':sha(R/'analysis/T2_CONFIRMATION_ANALYSIS.json'),'T3_synthesis_and_full_report_pending_review':True})
if __name__=='__main__':
 try:main()
 except Exception:
  detail=traceback.format_exc();write('provenance/T2_FOLLOWTHROUGH_FAILURE.json',{'utc':now().isoformat(),'traceback':detail})
  try:
   q=json.loads((R/'provenance/CURRENT_GPU_RESOURCE.json').read_text())
   if q.get('phase')=='confirmation' and not (R/'provenance'/('RESOURCE_STOPPED_'+q['id']+'.json')).exists():stop(q['id'],'Confirmation followthrough failure; private cache retained')
  except Exception:pass
  checkpoint('T2_CONFIRMATION_INCOMPLETE_EVIDENCE_PRESERVED',detail)
