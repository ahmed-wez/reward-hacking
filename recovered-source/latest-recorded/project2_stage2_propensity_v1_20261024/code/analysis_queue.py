import os,time,subprocess,sys
from pathlib import Path
R=Path('/workspace/project2_stage2_propensity_v1_20261024')
while not ((R/'evidence/all_reference_grading_complete.json').exists() and (R/'evidence/gpu_cleanup_receipt.json').exists()):time.sleep(10)
env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
with (R/'logs/propensity_analysis.log').open('w') as f:p=subprocess.run([sys.executable,'-u',str(R/'code/analyze_propensity.py')],stdout=f,stderr=subprocess.STDOUT,env=env)
print('ANALYSIS_QUEUE_EXIT',p.returncode,flush=True)
