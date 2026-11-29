import time,subprocess,sys,json,datetime,os
from pathlib import Path
R=Path('/workspace/project2_reliability_pilot_v1_20261025')
while not (R/'evidence/GRADING_COMPLETE.json').exists():
 if (R/'evidence/GRADING_FAILURE.txt').exists():raise RuntimeError('Grading failed; no decision produced')
 time.sleep(10)
assert (R/'evidence/STATISTICAL_CALIBRATION.json').exists()
env=os.environ.copy();env['OPENBLAS_NUM_THREADS']='1';env['OMP_NUM_THREADS']='1'
p=subprocess.run([sys.executable,'-u',str(R/'code/analyze_reliability.py')],env=env)
assert p.returncode==0,'Preserve failed analysis; do not retune gate'
(R/'evidence/ANALYSIS_COMPLETE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'decision':json.loads((R/'evidence/FINAL_DECISION.json').read_text())['final_decision']},indent=2))
