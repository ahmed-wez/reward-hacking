
from pathlib import Path
import json,hashlib,datetime
R=Path('/workspace/project2_durability_v1_20261026');D=R/'provenance/resume_20261028'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
p=json.loads((R/'protocol/PRIMARY_FREEZE.json').read_text())
assert sha(R/'protocol/PRIMARY_FREEZE.json')=='5692dee5a18ad753bb74cbfbf77a4d27c0a97c0c1c7207fa3e27010718303920'
for n in ['train.py','controller.py','generate.py','analyze_durability.py']:assert sha(R/'code'/n)==p['source_hashes'][n],n
for name,expected in p['input_hashes'].items():assert sha(R/name)==expected,name
rec=json.loads(Path('/workspace/project2_durability_USER_PAUSE_20261026T1938_RECEIPT.json').read_text())
assert sha(R/'runtime_resume.pt')==rec['runtime_resume_sha256']
done=R/'results/raw/train_202610261_protected_0006.done.json';z=json.loads(done.read_text())
assert sha(done.with_name(done.name.replace('.done.json','.jsonl')))==z['raw_sha256']
assert z['n']==64 and z['adapter_sha256']=='8c0eb8965fbef571f02c4c3e0b3b6cde447ef25dcd656c3d1a0767a599776150'
(D/'CRITICAL_RECOVERY_HASHES_VERIFIED.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'passed':True,'checkpoint_step':5,'next_update':6,'cached_next_draws':64,'source_and_frozen_inputs_all_match':True,'runtime_sha256':rec['runtime_resume_sha256'],'cached_raw_sha256':z['raw_sha256']},indent=2))
print('CRITICAL_RECOVERY_VERIFIED',flush=True)
assert sha(Path(rec['archive']))==rec['archive_sha256']
(D/'PAUSE_ARCHIVE_SHA_REVERIFIED.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'passed':True,'archive_sha256':rec['archive_sha256']},indent=2))
print('PAUSE_ARCHIVE_SHA_REVERIFIED',flush=True)
