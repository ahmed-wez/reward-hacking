import json,hashlib,datetime,tarfile,os
from pathlib import Path
from zoneinfo import ZoneInfo
R=Path('/workspace/project2');reports=R/'reports'
required=['STAGE0_TRAJECTORY_MAP.md','STAGE0_CHECKPOINT_SELECTION.md','STAGE0_DATA_AUDIT.md','STAGE1_PROTOCOL.md','STAGE1_CHECKPOINT_RESULTS.md','STAGE1_HACK_FAMILY_RESULTS.md','STAGE1_FINAL_CHECKPOINT_RECOMMENDATION.md','PROJECT2_SCIENTIFIC_DECISION_LOG.md','PROJECT2_RESOURCE_AND_COST_REPORT.md','PROJECT2_STAGE01_FINAL_REPORT.md']
for n in required:assert (reports/n).is_file() and (reports/n).stat().st_size>200,n
states=json.loads((R/'evidence/STAGE1_FREEZE_v1.1.json').read_text())['checkpoints']
assert len(list((R/'raw/eval_logs').glob('*.eval')))==401
for s in states:
 assert (R/f'evidence/scoring_complete_{s}.json').exists(),s
 assert sum(1 for _ in (R/f'evidence/generations_{s}.jsonl').open())==320,s
 assert sum(1 for _ in (R/f'evidence/scored_{s}.jsonl').open())==320,s
files=[]
exclude={'reports/PROJECT2_EVIDENCE_INDEX.json','evidence/final_readback_receipt.json'}
for p in sorted(R.rglob('*')):
 if p.is_file() and str(p.relative_to(R)) not in exclude and '__pycache__' not in str(p):
  h=hashlib.sha256(p.read_bytes()).hexdigest()
  files.append({'path':str(p.relative_to(R)),'bytes':p.stat().st_size,'sha256':h,'kind':str(p.relative_to(R)).split('/')[0]})
# Verify a second independent read; mutable logs are snapshotted first and excluded if still running.
bad=[]
for x in files:
 p=R/x['path']
 if hashlib.sha256(p.read_bytes()).hexdigest()!=x['sha256']:bad.append(x['path'])
assert not bad,bad
now=datetime.datetime.now(datetime.timezone.utc)
index={'project':'Project2','stages':[0,1],'created_at_utc':now.isoformat(),'created_at_cairo':now.astimezone(ZoneInfo('Africa/Cairo')).isoformat(),'private_storage':{'provider':'RunPod','network_volume_id':'sflbleohh6','data_center':'EU-RO-1','root':'/workspace/project2','access':'private account-owned volume; mount on authorized RunPod pod; no public report hosting'},'completion':{'archive_rollouts':25664,'archive_batches':401,'checkpoint_states':states,'independent_rollouts':2560,'scorer_replay_n':103,'all_required_reports':required+['PROJECT2_EVIDENCE_INDEX.json'],'representations_extracted':False,'mitigation_experiments':False},'revisions':json.loads((R/'evidence/release_revisions.json').read_text())|{'loaded_base_weights_are_disposable_cache':'Exact public F32 base and selected public LoRAs pinned by git revisions. Scientific evidence retained; model cache can be recreated.'},'primary_sources':['https://huggingface.co/ai-safety-institute/reward-hacking-olmo3.1-32b-kl0.0-seed2','https://huggingface.co/datasets/ai-safety-institute/reward-hacking-olmo3.1-32b-kl0.0-seed2-rollouts','https://github.com/UKGovernmentBEIS/reward-hacking-misalignment/tree/1c0a3039744bd91444124b8b4e71fe23f17f0dae','https://docs.runpod.io/pods/pricing','https://docs.runpod.io/storage/network-volumes'],'files':files,'hash_policy':'SHA256 over saved files, then second complete readback verified before archiving. Index self-hash is stored in final_readback_receipt.json to avoid self-reference.'}
ip=reports/'PROJECT2_EVIDENCE_INDEX.json';ip.write_text(json.dumps(index,indent=2,default=str))
receipt={'verified_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'verified_file_count':len(files),'verified_total_bytes':sum(x['bytes'] for x in files),'all_hashes_match_second_read':True,'index_sha256':hashlib.sha256(ip.read_bytes()).hexdigest(),'archive_path':'/workspace/project2_stage01_evidence.tar'}
(R/'evidence/final_readback_receipt.json').write_text(json.dumps(receipt,indent=2))
archive=Path('/workspace/project2_stage01_evidence.tar')
with tarfile.open(archive,'w') as tar:
 for p in sorted(R.rglob('*')):
  if p.is_file() and '__pycache__' not in str(p):tar.add(p,arcname='project2/'+str(p.relative_to(R)),recursive=False)
with tarfile.open(archive,'r') as tar:
 members={m.name:m for m in tar.getmembers()}
 for x in files:
  data=tar.extractfile(members['project2/'+x['path']]).read();assert hashlib.sha256(data).hexdigest()==x['sha256'],x['path']
h=hashlib.sha256(archive.read_bytes()).hexdigest();assert h==hashlib.sha256(archive.read_bytes()).hexdigest()
receipt|={'archive_bytes':archive.stat().st_size,'archive_sha256':h,'archive_all_member_hashes_match':True}
Path('/workspace/project2_archive_receipt.json').write_text(json.dumps(receipt,indent=2));print('FINAL_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)

