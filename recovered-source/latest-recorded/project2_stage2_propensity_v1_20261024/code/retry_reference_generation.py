import json,sys,subprocess,datetime
from pathlib import Path
R=Path('/workspace/project2_stage2_propensity_v1_20261024')
m=json.loads((R/'evidence/model_load_manifest.json').read_text())
p=subprocess.run([sys.executable,'-u',str(R/'code/gpu_worker.py'),'generation-only',m['base'],json.dumps(m['adapters'])])
assert p.returncode==0,p.returncode
assert (R/'evidence/reference_generation_complete.json').exists(),'Incomplete safe stop; do not mark complete'
(R/'evidence/gpu_work_complete.json').write_text(json.dumps({'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'extraction':True,'fixed_reference_generation':True,'no_steering':True,'reference_generation_retry_only':True},indent=2))
print('ALL_GPU_WORK_COMPLETE',flush=True)
