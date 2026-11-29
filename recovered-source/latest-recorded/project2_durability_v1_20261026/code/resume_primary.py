
from pathlib import Path
import subprocess,json,time,datetime,hashlib,traceback,shutil
R=Path('/workspace/project2_durability_v1_20261026')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
try:
 start=time.time()
 while True:
  log=(R/'logs/bootstrap_resume.log').read_text()
  if 'BASE_DOWNLOAD_DONE' in log:break
  assert time.time()-start<1200,'Pinned public base cache restoration timed out'
  if 'Traceback (most recent call last)' in log:raise RuntimeError(log[-2000:])
  time.sleep(5)
 base=Path(json.loads((R/'provenance/base_path.json').read_text())['path'])
 assert len(list(base.glob('*.safetensors')))==29
 protocol=json.loads((R/'protocol/PRIMARY_FREEZE.json').read_text())
 for n in ['controller.py','train.py','generate.py']:assert hashlib.sha256((R/'code'/n).read_bytes()).hexdigest()==protocol['source_hashes'][n]
 assert json.loads((R/'provenance/BASELINE_ADMISSION.json').read_text())['passed']
 assert json.loads((R/'provenance/RUNWAY_ADMISSION.json').read_text())['passed']
 assert not list((R/'results/training').glob('*.json'))
 for flag in ['STOP_GPU','AWAIT_CONDITIONAL_ANALYSIS']:(R/'protocol'/flag).unlink(missing_ok=True)
 preserve=R/'provenance/pre_resume_20261026T1905';preserve.mkdir(exist_ok=True)
 for n in ['INFERENCE_READY.json','GPU_ENVIRONMENT.json','BASE_HASH_VALIDATION.json','INFERENCE_STOPPED.json']:
  p=R/'provenance'/n
  if p.exists():shutil.copy2(p,preserve/n)
 (R/'provenance/INFERENCE_READY.json').unlink(missing_ok=True)
 assert not (R/'provenance/INFERENCE_FAILURE.json').exists()
 with (R/'logs/generate_resume.log').open('a') as f:
  infer=subprocess.Popen(['python3','-u',str(R/'code/generate.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
 while not (R/'provenance/INFERENCE_READY.json').exists():
  assert infer.poll() is None,'Inference initialization failed'
  assert time.time()-start<1800,'Inference readiness deadline'
  time.sleep(3)
 with (R/'logs/primary_training.log').open('a') as f:
  train=subprocess.Popen(['python3','-u',str(R/'code/train.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True)
 receipt={'utc':now(),'inference_pid':infer.pid,'trainer_pid':train.pid,'protocol_sha256':hashlib.sha256((R/'protocol/PRIMARY_FREEZE.json').read_bytes()).hexdigest(),'completed_baselines_reused_without_regeneration':1024,'financial_amendment':'User authorized proceeding on existing balance,50USD later. Prepaid reserve15USD and stage300USD cap remain.','base_weights_all29_hashes_verified_by_unchanged_generator':True}
 (R/'provenance/PRIMARY_RESUME_AFTER_FUNDING_INSTRUCTION.json').write_text(json.dumps(receipt,indent=2));print('PRIMARY_FIXED_RUN_RESUMED',json.dumps(receipt),flush=True)
except Exception:
 (R/'provenance/RESUME_LAUNCH_FAILURE.json').write_text(json.dumps({'utc':now(),'traceback':traceback.format_exc()},indent=2));raise
