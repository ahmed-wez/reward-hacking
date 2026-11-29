import json,subprocess,time,datetime
from pathlib import Path
R=Path('/workspace/project2');states=json.loads((R/'evidence/STAGE1_FREEZE_v1.1.json').read_text())['checkpoints']
for state in states:
 while not (R/f'evidence/input_ready_{state}.json').exists():time.sleep(10)
 if (R/f'evidence/scoring_complete_{state}.json').exists():continue
 with (R/f'logs/scoring_{state}.log').open('w') as f:r=subprocess.run(['python',str(R/'code/grade.py'),str(state)],stdout=f,stderr=subprocess.STDOUT)
 if r.returncode:
  print('GRADE_FAILED',state,r.returncode,flush=True);raise SystemExit(r.returncode)
 print('GRADE_COMPLETE',state,datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
print('ALL_SCORING_COMPLETE',flush=True)

