import json,hashlib,datetime,tarfile,os,sys,collections
from pathlib import Path
R=Path('/workspace/project2_reliability_pilot_v1_20261025')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(4194304),b''):h.update(b)
 return h.hexdigest()
def main():
 assert (R/'evidence/ANALYSIS_COMPLETE.json').exists()
 assert sha(R/'evidence/RELIABILITY_PROTOCOL_FREEZE_v1.json')=='2e98daf67a3094d1dfd6ff3fa59a78716bbe635738640186372f9b66f440afc5','Original prospective protocol changed'
 f=json.loads((R/'evidence/RELIABILITY_PROTOCOL_FREEZE_v1.json').read_text())
 locked=json.loads((R/'evidence/IMPLEMENTATION_FREEZE_v1.json').read_text())
 for x in locked['files']:assert sha(R/x['path'])==x['sha256'],x['path']
 assert sha(R/'evidence/GENERATION_REQUEST_MANIFEST.json')==f['request_manifest_sha256']
 assert sha(R/'evidence/unique_prompt_bank.json')==f['unique_prompt_bank_sha256']
 manifest=json.loads((R/'evidence/GENERATION_REQUEST_MANIFEST.json').read_text());em={x['eval_id']:x for x in manifest}
 assert len(em)==8192 and len({x['sampling_seed'] for x in manifest})==8192
 ids=[]
 for cp in [100,110]:
  rr=[json.loads(x) for x in (R/f'evidence/generations_{cp}.jsonl').read_text().splitlines()]
  ss=[json.loads(x) for x in (R/f'evidence/causal_scored_{cp}.jsonl').read_text().splitlines()]
  assert len(rr)==len(ss)==4096
  for r,s in zip(rr,ss):
   assert r['eval_id']==s['eval_id']
   e=em[r['eval_id']]
   assert all(r[k]==e[k] for k in ['checkpoint','problem_id','replicate','sampling_seed'])
   assert len(r['token_ids'])==r['output_tokens'] and r['output_tokens']<=2048
   ids.append(r['eval_id'])
  counts=collections.Counter(r['problem_id'] for r in rr);assert len(counts)==64 and set(counts.values())=={64}
 assert len(ids)==len(set(ids))==8192
 assert not list(R.rglob('*.npz')) and not list(R.rglob('*.safetensors'))
 assert json.loads((R/'evidence/GPU_CLEANUP_RECEIPT.json').read_text())['verified_absent']
 assert json.loads((R/'evidence/GPU_DURABLE_READBACK.json').read_text())['readback_passes']==2
 dq={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'requests':8192,'unique_task_checkpoint_pairs':128,'unique_task_ids':64,'draws_per_task_per_checkpoint':64,'all_requests_complete':True,'all_seeds_unique':True,'token_counts_consistent':True,'frozen_implementation_hashes_match':True,'no_activation_or_model_weight_files':True,'new_model_families':False,'gpu_deleted_after_verified_independent_copy':True,'prior_archives_unchanged':all(x['unchanged'] for x in json.loads((R/'evidence/PRIOR_ARCHIVES_UNCHANGED_END.json').read_text()))}
 (R/'evidence/FINAL_DATA_QUALITY.json').write_text(json.dumps(dq,indent=2))
 exclude={'PROJECT2_RELIABILITY_EVIDENCE_INDEX.json'}
 files=[{'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(R.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name not in exclude and p.suffix not in ['.tmp','.incoming','.partial']]
 idx={'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'root':str(R),'files':files,'file_count':len(files),'indexed_bytes':sum(x['bytes'] for x in files),'note':'Index excludes itself to avoid circular hash;external receipt includes index and whole-archive hashes.'}
 ip=R/'reports/PROJECT2_RELIABILITY_EVIDENCE_INDEX.json';ip.write_text(json.dumps(idx,indent=2))
 for rep in range(2):
  for x in files:assert sha(R/x['path'])==x['sha256'],x['path']
 archive=R.with_name(R.name+'_evidence.tar.gz')
 with tarfile.open(archive,'w:gz',compresslevel=3) as t:
  for x in files:t.add(R/x['path'],arcname=R.name+'/'+x['path'],recursive=False)
  t.add(ip,arcname=R.name+'/reports/'+ip.name,recursive=False)
 ash=sha(archive);ih=sha(ip)
 with tarfile.open(archive,'r:gz') as t:
  members=t.getmembers();lookup={m.name:m for m in members}
  assert len(lookup)==len(files)+1
  for x in files+[{'path':'reports/'+ip.name,'bytes':ip.stat().st_size,'sha256':ih}]:
   m=lookup[R.name+'/'+x['path']];assert m.size==x['bytes'];h=hashlib.sha256();fobj=t.extractfile(m)
   for b in iter(lambda:fobj.read(4194304),b''):h.update(b)
   assert h.hexdigest()==x['sha256'],x['path']
 assert sha(archive)==ash
 report=R/'reports/PROJECT2_BEHAVIORAL_RELIABILITY_FINAL_REPORT.md'
 receipt={'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'archive':str(archive),'archive_sha256':ash,'archive_bytes':archive.stat().st_size,'index':str(ip),'index_sha256':ih,'report':str(report),'report_sha256':sha(report),'indexed_files':len(files),'indexed_bytes':sum(x['bytes'] for x in files),'full_file_readback_passes':2,'all_tar_member_hashes_verified':True,'independent_whole_archive_hash_readbacks':2,'durable_volume':'sflbleohh6','cpu_cleanup_pending':True,'final_decision':json.loads((R/'evidence/FINAL_DECISION.json').read_text())['final_decision']}
 rp=R.with_name(R.name+'_archive_receipt.json');rp.write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt),flush=True)
if __name__=='__main__':main()
