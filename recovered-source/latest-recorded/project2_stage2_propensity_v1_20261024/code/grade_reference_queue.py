import time,subprocess,sys,json,datetime
from pathlib import Path
R=Path('/workspace/project2_stage2_propensity_v1_20261024')
for state in [10,150,400]:
 while not (R/f'evidence/input_ready_{state}.json').exists():time.sleep(10)
 with (R/f'logs/grade_{state}.log').open('w') as f:p=subprocess.run([sys.executable,'-u',str(R/'code/grade_reference.py'),str(state)],stdout=f,stderr=subprocess.STDOUT)
 assert p.returncode==0,(state,p.returncode)
 print('REFERENCE_GRADING_COMPLETE',state,datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
(R/'evidence/all_reference_grading_complete.json').write_text(json.dumps({'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'n':768,'states':[10,150,400]},indent=2))
