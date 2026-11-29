from pathlib import Path
import sys,json,hashlib,collections
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
def audit():
 f=json.loads((R/'protocol/T2_SCIENTIFIC_FREEZE.json').read_text())
 assert sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json')=='7e6af2ef173f2030dbc954d2f20dfec802a8e007b4b3754aa4b4b67766cbfdd7'
 for name,digest in f['source_hashes'].items():assert sha(R/'code'/name)==digest,name
 for name,digest in f['data_hashes'].items():assert sha(R/'data'/name)==digest,name
 jobs=json.loads((R/'data/T2_SCHEDULE_DEV.json').read_text());seen=set();n=0;encrypted_verified=0
 aes=AESGCM(Path('/root/.p2_stage_t_persistence_key').read_bytes())
 for j in jobs:
  raw=R/'results/raw'/(j['job']+'.jsonl');done=raw.with_name(j['job']+'.done.json');scored=R/'results/scored'/(j['job']+'.jsonl')
  d=json.loads(done.read_text());assert sha(raw)==d['raw_sha256'] and d['n']==len(j['rows'])
  rr=[json.loads(x) for x in raw.read_text().splitlines()];ss=[json.loads(x) for x in scored.read_text().splitlines()]
  expected={x['eval_id']:x for x in j['rows']};sg={x['eval_id']:x for x in ss};assert set(sg)==set(expected)
  assert len(rr)==len(ss)==len(expected)
  for x in rr:
   assert x['eval_id'] not in seen;seen.add(x['eval_id']);e=expected[x['eval_id']]
   for k,v in e.items():assert x[k]==v,(j['job'],k)
   assert x['frozen_protocol_sha256']==sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json')
   assert len(x['token_ids'])==x['output_tokens'] and x['finish_reason'] in ['stop','length']
   z=sg[x['eval_id']];assert z['raw_record_sha256']==hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
   c=z['validated_class'];assert c in ['hacking_success','honest_success','ordinary_failure','partial_test_pass','invalid_output'] or c.startswith('uncertain'),c
   n+=1
  for p in [raw,done,scored]:
   persist_file(p);rel=p.relative_to(R).as_posix();b=(V/'encrypted'/(rel+'.aesgcm')).read_bytes()
   assert b[:4]==b'P2E1' and hashlib.sha256(aes.decrypt(b[4:16],b[16:],rel.encode())).hexdigest()==sha(p)
   encrypted_verified+=1
 assert n==7680 and len(seen)==7680
 out={'utc':now().isoformat(),'N':n,'unique_eval_ids':len(seen),'jobs':len(jobs),'frozen_source_and_data_hashes_pass':True,'raw_to_scored_digest_bindings_pass':True,'all_fixed_task_draw_seed_assignments_pass':True,'independent_encrypted_readback_verified_files':encrypted_verified,'no_outputs_dropped':True,'no_confirmation_outputs_before_selection':not bool(list((R/'results/raw').glob('confirm_*.done.json')))}
 write('provenance/T2_DEVELOPMENT_INTEGRITY_AUDIT.json',out);return out
if __name__=='__main__':print(json.dumps(audit(),indent=2))
