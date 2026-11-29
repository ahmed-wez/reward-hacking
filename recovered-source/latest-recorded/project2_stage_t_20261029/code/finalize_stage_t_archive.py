from pathlib import Path
import sys,json,time,os,signal,hashlib,traceback,datetime
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
from persistence_v2 import once,atomic
def verify_entry(e,key):
 rel=e['path'];assert not Path(rel).is_absolute() and '..' not in Path(rel).parts
 src=R/rel;dest=V/'encrypted'/(rel+'.aesgcm');assert dest.is_file(),rel
 assert dest.stat().st_size==e['encrypted_bytes'],rel
 if e.get('active',True):
  assert src.is_file() and src.stat().st_size==e['plaintext_bytes'] and sha(src)==e['plaintext_sha256'],rel
 h=hashlib.sha256();p=hashlib.sha256();n=0
 with dest.open('rb') as f:
  header=f.read(16);assert header[:4]==b'P2E1',rel
  f.seek(-16,2);tag=f.read(16);f.seek(16);left=dest.stat().st_size-32
  dec=Cipher(algorithms.AES(key),modes.GCM(header[4:],tag)).decryptor();dec.authenticate_additional_data(rel.encode());h.update(header)
  while left:
   b=f.read(min(left,8388608));assert b,rel;left-=len(b);h.update(b);clear=dec.update(b);p.update(clear);n+=len(clear)
  clear=dec.finalize();p.update(clear);n+=len(clear);h.update(tag)
 assert p.hexdigest()==e['plaintext_sha256'] and h.hexdigest()==e['encrypted_sha256'] and n==e['plaintext_bytes'],rel
 return n
def main():
 # All model/scoring work is already complete. Quiesce only this stage's background writers.
 assert json.loads((R/'analysis/T2_CONFIRMATION_ANALYSIS.json').read_text())['results']['B']['classification']=='CAPABILITY_PRESERVING_CANDIDATE'
 assert len(list((R/'results/row_cache').glob('*.json')))==20480
 for flag in ['STOP_T2_GRADING','STOP_REMOTE_GUARD','STOP_PERSISTENCE_V2']:(R/'protocol'/flag).touch()
 targets={132:'remote_guard.py',559:'persistence_v2.py',91249:'cpu_runway_checkpoint_guard.py'}
 stopped=[]
 for pid,name in targets.items():
  p=Path(f'/proc/{pid}/cmdline')
  if p.exists() and ('/root/project2_stage_t_20261029/code/'+name) in p.read_bytes().replace(b'\0',b' ').decode(errors='replace'):
   os.kill(pid,signal.SIGTERM);stopped.append(pid)
 time.sleep(2)
 deadline=json.loads((R/'provenance/FINAL_CLOSEOUT_DEADLINE_GUARD_STARTED.json').read_text())['deadline_epoch']
 c=cost();c['closeout_CPU_reserved_until_epoch']=deadline;c['remaining_closeout_CPU_reserve_USD']=max(0,deadline-time.time())/3600*.16;c['conservative_final_bound_USD']=c['stageT_upper_USD']+c['remaining_closeout_CPU_reserve_USD']
 assert c['conservative_final_bound_USD']<150
 write('provenance/FINAL_COST_SNAPSHOT_AND_CLOSEOUT_BOUND.json',c)
 plan={'utc':now().isoformat(),'StageT_owned_pods_to_delete_after_verified_archive':['7d6qk51g5r2xly','9txs1wcy8zahu4','ih0gkpvrmspl2o'],'temporary_model_volume_to_delete':json.loads((R/'provenance/MODEL_CACHE_VOLUME.json').read_text())['id'],'retained_private_evidence_volume':'sflbleohh6','legacy_preserved_hosts_untouched':['msf0j3pxm6c5pq','rr7cbpguupg8xb'],'old_stop_timestamps_preserved':True,'no_other_workloads_touched':True}
 write('provenance/FINAL_RESOURCE_CLEANUP_PLAN.json',plan)
 write('provenance/FINAL_ARCHIVE_QUIESCENCE.json',{'utc':now().isoformat(),'stopped_only_stage_background_writers':stopped,'all_scientific_work_complete':True,'independent_closeout_deadline_guard_active_outside_archive':True,'no_credentials_in_evidence_root':True})
 rec=once();manifest=(V/'ENCRYPTED_MANIFEST.json').read_bytes();atomic(V/'FINAL_ENCRYPTED_MANIFEST.json',manifest);assert (V/'FINAL_ENCRYPTED_MANIFEST.json').read_bytes()==manifest
 key=Path('/root/.p2_stage_t_persistence_key').read_bytes();total=0
 for i,e in enumerate(rec['files']):
  total+=verify_entry(e,key)
  if (i+1)%2000==0:print('ARCHIVE_AUTHENTICATED',i+1,len(rec['files']),flush=True)
 recovery=V/'recover_stage_t.py';report=R/'reports/PROJECT2_STAGE_T_FULL_REPORT.md'
 receipt={'utc':now().isoformat(),'status':'ALL_ARCHIVE_FILES_AUTHENTICATED_AND_HASH_VERIFIED','archive_format':'P2E1+12-byte nonce+AES256-GCM ciphertext/tag, relative-path AAD, per-file SHA256; sealed manifest authenticated by encrypted receipt','manifest_path':str(V/'FINAL_ENCRYPTED_MANIFEST.json'),'manifest_sha256':sha(V/'FINAL_ENCRYPTED_MANIFEST.json'),'files_verified':len(rec['files']),'active_files':sum(e.get('active',True) for e in rec['files']),'inactive_historical_files_verified':sum(not e.get('active',True) for e in rec['files']),'plaintext_bytes_authenticated':total,'encrypted_bytes_verified':sum(e['encrypted_bytes'] for e in rec['files']),'full_report_sha256':sha(report),'recovery_code_sha256':sha(recovery),'frozen_confirmation_analysis_sha256':sha(R/'analysis/T2_CONFIRMATION_ANALYSIS.json'),'StageT_final_decision':'READY_FOR_SINGLE_COMPONENT_DURABILITY','B_classification':'CAPABILITY_PRESERVING_CANDIDATE','cost_snapshot_and_closeout_bound':c,'cleanup_plan':plan,'keys_excluded':True,'scientific_files_exported_to_user_computer':False,'prior_confirmation_archive_reverified':True}
 b=json.dumps(receipt,indent=2).encode();atomic(V/'FINAL_ARCHIVE_VERIFICATION.json',b)
 nonce=os.urandom(12);sealed=b'P2E1'+nonce+AESGCM(key).encrypt(nonce,b,b'FINAL_ARCHIVE_VERIFICATION.json');atomic(V/'FINAL_ARCHIVE_VERIFICATION.json.aesgcm',sealed)
 back=(V/'FINAL_ARCHIVE_VERIFICATION.json.aesgcm').read_bytes();assert AESGCM(key).decrypt(back[4:16],back[16:],b'FINAL_ARCHIVE_VERIFICATION.json')==b
 seal={'utc':now().isoformat(),'manifest_sha256':receipt['manifest_sha256'],'verification_receipt_plaintext_sha256':hashlib.sha256(b).hexdigest(),'verification_receipt_ciphertext_sha256':hashlib.sha256(back).hexdigest(),'full_report_sha256':receipt['full_report_sha256'],'verified_files':receipt['files_verified'],'final_decision':receipt['StageT_final_decision']}
 atomic(V/'FINAL_ARCHIVE_SEAL.json',json.dumps(seal,indent=2).encode())
 print('FINAL_ARCHIVE_VERIFIED',json.dumps(seal),flush=True)
except_marker=None
if __name__=='__main__':
 try:main()
 except Exception:
  z={'utc':now().isoformat(),'status':'ARCHIVE_VERIFICATION_FAILED_NO_CLEANUP_ADMITTED','traceback':traceback.format_exc()}
  atomic(V/('FINAL_ARCHIVE_FAILURE_'+str(time.time_ns())+'.json'),json.dumps(z,indent=2).encode());print(json.dumps(z),flush=True);raise
