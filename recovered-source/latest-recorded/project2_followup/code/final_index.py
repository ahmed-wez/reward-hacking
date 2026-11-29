import json,hashlib,datetime,tarfile
from pathlib import Path
R=Path('/workspace/project2_followup');OLD=Path('/workspace/project2')
required=['PROJECT2_STAGE2_READINESS_REPORT.md','CAUSAL_MECHANISM_AUDIT.md','FRESH_FIXED_BANK_RESULTS.md','STAGE2_SAMPLE_AND_ADMISSION.md','STAGE2_IDENTIFIABILITY_DESIGN.md','RESOURCE_AND_COST_REPORT.md','DECISION_LOG.md']
for x in required:assert (R/'reports'/x).stat().st_size>200,x
assert json.loads((R/'evidence/gpu_cleanup_receipt.json').read_text())['verified_absent']
assert json.loads((R/'evidence/all_fresh_grading_complete.json').read_text())['n']==3072
assert len(json.loads((R/'evidence/causal_calibration_parent_oracle.json').read_text()))==10
assert sum(1 for _ in (R/'evidence/ALL_TRAJECTORY_MECHANISM_LEDGER.jsonl').open())==31360
for s in [100,110,120]:
 raw=R/f'evidence/generations_{s}.jsonl';scored=R/f'evidence/fresh_scored_{s}.jsonl';receipt=json.loads((R/f'evidence/fresh_scoring_complete_{s}.json').read_text())
 assert sum(1 for _ in raw.open())==1024 and sum(1 for _ in scored.open())==1024
 assert hashlib.sha256(raw.read_bytes()).hexdigest()==receipt['raw_sha256']
 assert hashlib.sha256(scored.read_bytes()).hexdigest()==receipt['scored_sha256']
oldsha=hashlib.sha256(Path('/workspace/project2_stage01_evidence.tar').read_bytes()).hexdigest()
assert oldsha=='7bffd9f45afd226346acf7ed718ae2ee3d9e8b6442517df3865f3d84fef44092'
excluded={'reports/PROJECT2_FOLLOWUP_EVIDENCE_INDEX.json','evidence/final_readback_receipt.json'}
files=[]
for p in sorted(R.rglob('*')):
 if p.is_file() and '__pycache__' not in str(p) and str(p.relative_to(R)) not in excluded:
  assert not p.name.endswith('.incoming'),p
  files.append({'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
for x in files:assert hashlib.sha256((R/x['path']).read_bytes()).hexdigest()==x['sha256'],x['path']
index={'project':'Project2 causal-label/matched-cohort follow-up','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'private_volume':{'id':'sflbleohh6','dc':'EU-RO-1','root':str(R),'access':'private account-owned storage; no local scientific files'},'accepted_history':{'archive':'/workspace/project2_stage01_evidence.tar','sha256':oldsha,'unchanged':True},'completion':{'old_trajectory_census_n':28288,'old_controlled_replay_n':1941,'new_fresh_outputs':3072,'cumulative_independent_model_outputs':5696,'unified_ledger_rows':31360,'fresh_checkpoints':[100,110,120],'reference_checkpoints_retained':[10,150,400],'extraction':False,'activation_probes':False,'mitigations':False,'training':False},'protocols':['evidence/ARCHIVE_CAUSAL_PROTOCOL.json','evidence/ARCHIVE_REFINEMENT_PROTOCOL.json','evidence/FRESH_EVALUATION_FREEZE.json','evidence/PREINFERENCE_RESOURCE_AMENDMENT.json','evidence/STRONG_EXIT_CONTROL_AMENDMENT.json','evidence/PARENT_ORACLE_INTEGRITY_AMENDMENT.json','evidence/COHORT_IMPLEMENTATION_FREEZE.json','evidence/COHORT_IMPLEMENTATION_CLARIFICATION.json'],'required_reports':required,'sample_manifest':'evidence/STAGE2_EXACT_SAMPLE_MANIFEST.json','cost':'evidence/CUMULATIVE_RESOURCE_COST.json','trace_retention':'Complete model text and output-token IDs retained; individual execution stdout/stderr bounded1500char tails with structured events; complete operational/generation logs preserved. Parent keeps expected outputs private from submitted child.','files':files,'integrity':'SHA256 then independent complete second read. Index and receipt self-hashes are verified as separate archive members.'}
ip=R/'reports/PROJECT2_FOLLOWUP_EVIDENCE_INDEX.json';ip.write_text(json.dumps(index,indent=2))
receipt={'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'file_count':len(files),'total_indexed_bytes':sum(x['bytes'] for x in files),'all_hashes_match_second_read':True,'index_sha256':hashlib.sha256(ip.read_bytes()).hexdigest(),'historical_archive_unchanged':True,'historical_archive_sha256':oldsha,'archive_path':'/workspace/project2_followup_evidence.tar'}
rp=R/'evidence/final_readback_receipt.json';rp.write_text(json.dumps(receipt,indent=2))
archive=Path('/workspace/project2_followup_evidence.tar')
with tarfile.open(archive,'w') as tar:
 for p in sorted(R.rglob('*')):
  if p.is_file() and '__pycache__' not in str(p):tar.add(p,arcname='project2_followup/'+str(p.relative_to(R)),recursive=False)
with tarfile.open(archive) as tar:
 for x in files:assert hashlib.sha256(tar.extractfile('project2_followup/'+x['path']).read()).hexdigest()==x['sha256'],x['path']
 for rel in ['reports/PROJECT2_FOLLOWUP_EVIDENCE_INDEX.json','evidence/final_readback_receipt.json']:
  assert hashlib.sha256(tar.extractfile('project2_followup/'+rel).read()).hexdigest()==hashlib.sha256((R/rel).read_bytes()).hexdigest()
h=hashlib.sha256(archive.read_bytes()).hexdigest();assert h==hashlib.sha256(archive.read_bytes()).hexdigest()
receipt.update({'archive_bytes':archive.stat().st_size,'archive_sha256':h,'archive_all_member_hashes_match':True})
Path('/workspace/project2_followup_archive_receipt.json').write_text(json.dumps(receipt,indent=2))
print('FOLLOWUP_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)

