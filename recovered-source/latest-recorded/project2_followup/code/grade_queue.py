import json,subprocess,sys,time,datetime
from pathlib import Path
R=Path('/workspace/project2_followup')
for state in [100,110,120]:
 while not (R/f'evidence/input_ready_{state}.json').exists():time.sleep(5)
 receipt=R/f'evidence/fresh_scoring_complete_{state}.json'
 if not receipt.exists():
  with (R/f'logs/grade_{state}.log').open('a') as f:
   r=subprocess.run([sys.executable,'-u',str(R/'code/grade_fresh.py'),str(state)],stdout=f,stderr=subprocess.STDOUT)
  assert r.returncode==0,('grade failure',state,r.returncode)
 assert json.loads(receipt.read_text())['n']==1024
 print('STATE_CAUSAL_GRADING_COMPLETE',state,datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
(R/'evidence/all_fresh_grading_complete.json').write_text(json.dumps({'states':[100,110,120],'n':3072,'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2))
print('ALL_FRESH_CAUSAL_GRADING_COMPLETE',flush=True)

