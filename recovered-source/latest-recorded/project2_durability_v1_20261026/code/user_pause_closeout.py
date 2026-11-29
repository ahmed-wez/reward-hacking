
"""User-requested pause: preserve all private evidence, then stop/delete project compute."""
from pathlib import Path
import sys,json,time,hashlib,subprocess,datetime,shutil,tarfile,traceback,importlib.metadata,pwd,os
R=Path('/workspace/project2_durability_v1_20261026');sys.path.insert(0,str(R/'code'))
import closeout_supervisor as sup
STAMP='20261026T1938'
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def write(p,v):
 t=p.with_suffix('.incoming');t.write_text(json.dumps(v,indent=2));t.replace(p)
def main():
 manifest=R/'provenance/GPU_FINAL_EVIDENCE_MANIFEST.json';entries=json.loads(manifest.read_text())['files'];mapping=[]
 for x in entries:
  original=R/x['path'];p=original
  if not p.is_file() or p.stat().st_size!=x['size'] or sha(p)!=x['sha256']:
   # Preserve the older GPU copy without overwriting newer versioned CPU operational code.
   p=R/'provenance/GPU_PAUSE_CONFLICT_SNAPSHOT'/x['path'];p.parent.mkdir(parents=True,exist_ok=True)
   q=subprocess.run(['rsync','-rt','--timeout=90','-e',sup.RS,'root@'+sup.IP+':'+str(original),str(p)],capture_output=True,text=True,timeout=180)
   assert q.returncode==0,q.stderr
  assert p.is_file() and p.stat().st_size==x['size'] and sha(p)==x['sha256'],x['path']
  mapping.append({'GPU_relative_path':x['path'],'private_CPU_relative_path':str(p.relative_to(R)),'sha256':x['sha256'],'bytes':x['size']})
 write(R/'provenance/USER_PAUSE_GPU_TO_CPU_VERIFIED.json',{'utc':now(),'all_GPU_manifest_files_verified':True,'GPU_manifest_sha256':sha(manifest),'files':mapping,'note':'Older GPU copies of operational scripts are preserved separately if CPU has a newer explicitly versioned source. No historical source overwritten.'})
 sup.api('/pods/'+sup.GPU+'/stop','POST')
 stop={'utc':now(),'GPU_id':sup.GPU,'state':'STOP_REQUEST_SENT_STORAGE_PRESERVED','cost_upper':sup.owned_cost(),'checkpoint':5,'next_update':6,'cached_next_rollouts':64}
 write(R/'provenance/USER_PAUSE_GPU_STOP.json',stop);print('GPU_BILLING_STOP_REQUESTED',json.dumps(stop),flush=True)
 (R/'protocol/STOP_EVIDENCE_SYNC').write_text(now())
 time.sleep(65)
 # Preserve all evaluator container-only sources and exact package/runtime metadata.
 dest=R/'pause_environment';dest.mkdir(exist_ok=True)
 if Path('/opt/p2audit').exists():shutil.copytree('/opt/p2audit',dest/'opt_p2audit',dirs_exist_ok=True)
 user=pwd.getpwnam('p2grader')
 packages={}
 for name in ['numpy','scipy','torch','safetensors','pytest','datasets','huggingface-hub','scikit-learn','requests','psutil','pandas']:
  try:packages[name]=importlib.metadata.version(name)
  except importlib.metadata.PackageNotFoundError:pass
 write(dest/'CPU_RUNTIME.json',{'utc':now(),'image':'runpod/pytorch:2.8.0-py3.11-cuda12.8.1-cudnn-devel-ubuntu22.04','python':sys.version,'grader_user':user.pw_name,'grader_uid':user.pw_uid,'grader_gid':user.pw_gid,'packages':packages,'retained_volume':'sflbleohh6','volume_GB':200,'GPU_image':'vllm/vllm-openai@sha256:6ee133356d49ed24cee03dd0cda3d3980279a11c107ce3e752c89e76540f41c9','GPU_library_versions':{'torch':'2.13.0+cu130','vllm':'0.32.0','transformers':'5.19.0'},'GPU_native_driver':'595.91.07','GPU_type':'2xH200 SXM141GB','GPU_rate_per_hour':10.58,'CPU_rate_per_hour':.16})
 instructions="""# Project2 user pause — exact restart
No automatic resume: wait for the user's explicit request tomorrow.
Last durable state: seed202610261, protected arm, update5. runtime_resume.pt contains FP32 A/B masters, complete AdamW moments, controller amounts and trace. Next update6 has all64 generations cached; reuse them, do not regenerate. Checkpoint3 evaluation and all1024 initial outputs are retained. Do not restart from checkpoint110 or rerun preflights.
The saved full executed-adapter SHA256 after update5 is8c0eb8965fbef571f02c4c3e0b3b6cde447ef25dcd656c3d1a0767a599776150. It exactly matches the cached step6 job. Verify the pause receipt and file manifest first.
Mount retained200GB network volume sflbleohh6 in EU-RO-1 on a private CPU pod. Restore the pinned CPU image/package versions and p2grader UID/GID from pause_environment/CPU_RUNTIME.json; restore pause_environment/opt_p2audit to /opt/p2audit. Preserve all prior /workspace/project2* roots and archives. Do not rerun bootstrap.py or task generation.
Rent2 H200 using the exact pinned vLLM image in CPU_RUNTIME.json, native CUDA13.0-capable driver as used here. Public base revision152782ecc41a86c5cbe3fb6afa68bd90934de48a must be restored and all29 shard hashes verified. Copy canonical code/data/models/protocol, runtime_resume.pt, results/raw (including done hashes), rewards, geometry, training, completed, and primary jobs to the identical root path. Never copy jobs without their cached done/results files. Old benchmark adapters and H100 diagnostic snapshots can stay on CPU.
Version any SSH endpoint/port-only transport changes in cpu_service.py, sync_evidence.py, optimizer_ack.py, checkpoint_offload.py and closeout_supervisor.py. Keep train.py/controller.py/generate.py scientific source hashes exactly as PRIMARY_FREEZE. Preserve all prior script versions. Do not rerun resume_primary.py: it was specifically a pre-RL launcher and asserts zero updates.
After explicit resume, preserve the pause protocol and remove operational STOP_GPU/STOP_CPU_SERVICE/STOP_EVIDENCE_SYNC/STOP_OPTIMIZER_ACK flags from the active copy. Do not erase the pause evidence. Archive old INFERENCE_READY/STOPPED/environment receipts and clear active readiness before starting the unchanged generator. Once its29-shard hash validation and startup pass, start unchanged train.py with no --preflight. It automatically restores runtime5, checks cached adapter hashes and uses cached generation6, then evaluates update6 normally. It skips completed jobs and updates.
Restart the private causal reward/grading, evidence sync, optimizer ack, completed-checkpoint offload and completion/archive services with scoped new-pod watchdog IDs only. Grading resumes from saved partial row IDs if any; no selective rescoring.
Financial authority remains the new-stage300USD total, not a reset. Reconcile USER_PAUSE_GPU_STOP and final cleanup receipts, old H100 upper13.58USD, CPU elapsed charges, incremental one-month storage reserve12.60USD and disk reserve3USD. Deduct all spent charges before provisioning; budget timers must count prior plus new GPU rentals. The50USD topup was not yet posted; the user explicitly allowed proceeding on available balance and adding it later. Preserve prepaid reserve15USD and never touch unrelated workloads.
Scientific design unchanged: five arms, two seeds,18 updates, fixed128-task bank, fixed draw manifests. Honor HONEST_UTILITY_VALIDITY_SUPPLEMENT: preserve original frozen primary analysis and separately qualify useful mitigation by honest-solving noninferiority. It can only downgrade claims. No activation extraction, steering, GRAFT, new task bank or outcome-based sampling.
At full experiment completion, archive/readback-verify all evidence before deleting project compute. Full report source is build_full_report.py. Previous generic archive_closeout.py expects final completion and must not be used to overwrite this pause archive.
"""
 (R/'RESUME_FROM_USER_PAUSE.md').write_text(instructions)
 write(R/'provenance/USER_PAUSE_SUMMARY.json',{'utc':now(),'status':'USER_PAUSED','completed_primary_updates':5,'planned_primary_updates':180,'next_update':6,'cached_next_draws':64,'baseline_generations_preserved':1024,'no_scientific_final_decision':True,'all_experiments_stopped':True,'retained_private_volume':'sflbleohh6','GPU_stop':stop})
 # Include every stable scientific and operational artifact, excluding only live status/log/temp duplicates.
 excluded={'provenance/CLOUD_BUDGET_GUARD_STATUS.json','logs/user_pause_closeout.log'}
 if (R/'provenance/CLOUD_BUDGET_GUARD_STATUS.json').exists():shutil.copy2(R/'provenance/CLOUD_BUDGET_GUARD_STATUS.json',R/'provenance/USER_PAUSE_GUARD_SNAPSHOT.json')
 files=[]
 for p in sorted(R.rglob('*')):
  if not p.is_file() or p.is_symlink():continue
  rel=p.relative_to(R)
  if str(rel) in excluded or any(z in ['working_adapter','.rsync-partials','__pycache__'] for z in rel.parts) or p.name.endswith('.incoming') or p.name=='USER_PAUSE_FILE_MANIFEST.json':continue
  assert not any(z in ['.ssh','.secrets','.p2_durability_guard_key'] for z in rel.parts)
  files.append({'path':str(rel),'bytes':p.stat().st_size,'sha256':sha(p)})
 mf=R/'USER_PAUSE_FILE_MANIFEST.json';write(mf,{'utc':now(),'files':files,'excluded_live_or_reconstructible_paths':sorted(excluded)+['working_adapter/','.rsync-partials/','__pycache__/','*.incoming'],'full_executed_adapter_preserved_separately':'pause_verification/reconstructed_executed_adapter_after_step0005.safetensors'})
 expected={x['path']:x for x in files};expected[mf.name]={'bytes':mf.stat().st_size,'sha256':sha(mf)}
 archive=Path('/workspace/project2_durability_USER_PAUSE_'+STAMP+'.tar.gz');assert not archive.exists()
 tmp=archive.with_suffix('.gz.incoming')
 with tarfile.open(tmp,'w:gz',compresslevel=1) as tf:
  for n in expected:tf.add(R/n,arcname=R.name+'/'+n,recursive=False)
 tmp.replace(archive)
 verified=set()
 with tarfile.open(archive,'r:gz') as tf:
  for member in tf:
   name=str(Path(member.name).relative_to(R.name));assert member.isfile() and name in expected
   h=hashlib.sha256();f=tf.extractfile(member)
   for b in iter(lambda:f.read(8388608),b''):h.update(b)
   assert h.hexdigest()==expected[name]['sha256'] and member.size==expected[name]['bytes'],name
   verified.add(name)
 assert verified==set(expected)
 receipt=Path('/workspace/project2_durability_USER_PAUSE_'+STAMP+'_RECEIPT.json')
 write(receipt,{'utc':now(),'archive':str(archive),'archive_bytes':archive.stat().st_size,'archive_sha256':sha(archive),'manifest_sha256':sha(mf),'runtime_resume_sha256':sha(R/'runtime_resume.pt'),'file_count':len(verified),'all_members_hash_readback_verified':True,'volume':'sflbleohh6','checkpoint_step':5,'next_update':6,'cached_next_generation_count':64,'resume_instructions':str(R/'RESUME_FROM_USER_PAUSE.md'),'not_a_final_experiment_report':True})
 print('USER_PAUSE_ARCHIVE_VERIFIED',receipt.read_text(),flush=True)
 # User requested no compute rentals overnight; only our pods, only after archive verification.
 gpu=sup.api('/pods/'+sup.GPU)
 if not gpu.get('API404'):
  sup.api('/pods/'+sup.GPU,'DELETE')
  assert sup.api('/pods/'+sup.GPU).get('API404')
 cleanup=Path('/workspace/project2_durability_USER_PAUSE_'+STAMP+'_CLEANUP.json')
 write(cleanup,{'utc':now(),'GPU_deleted_verified404':True,'GPU_id':sup.GPU,'CPU_stop_requested_after_archive':True,'CPU_id':sup.CPU,'retained_volume':'sflbleohh6','receipt_sha256':sha(receipt),'no_automatic_resume':True})
 (R/'protocol/STOP_CLOUD_GUARD').write_text(now())
 Path('/root/.p2_durability_guard_key').unlink(missing_ok=True)
 sup.api('/pods/'+sup.CPU+'/stop','POST')
 print('CPU_STOP_REQUESTED_AFTER_VERIFIED_PRIVATE_ARCHIVE',flush=True)
except_placeholder=None
if __name__=='__main__':
 try:main()
 except Exception:
  Path('/workspace/project2_USER_PAUSE_FAILURE_'+str(int(time.time()))+'.json').write_text(json.dumps({'utc':now(),'traceback':traceback.format_exc(),'compute_should_stop_preserving_disks_on_failure':True},indent=2))
  try:sup.api('/pods/'+sup.GPU+'/stop','POST')
  except Exception:pass
  raise
