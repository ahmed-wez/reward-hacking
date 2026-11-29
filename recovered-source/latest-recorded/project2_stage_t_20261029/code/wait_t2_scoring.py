from pathlib import Path
import sys,time,json,traceback
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
def wait_scored(job_names,deadline_hours=16):
 start=time.time();scheduled={x['job']:x for p in (R/'data').glob('T2_SCHEDULE_*.json') for x in json.loads(p.read_text())}
 expected={j:len(scheduled[j]['rows']) for j in job_names}
 while time.time()-start<deadline_hours*3600:
  if (R/'provenance/T2_GRADING_FAILURE.json').exists():raise RuntimeError('T2_GRADING_FAILURE exists')
  if all((R/'results/scored'/(j+'.jsonl')).exists() for j in job_names):
   for j,n in expected.items():
    p=R/'results/scored'/(j+'.jsonl');assert sum(1 for _ in p.open())==n;persist_file(p)
   return sum(expected.values())
  budget();time.sleep(30)
 raise TimeoutError('Fixed scoring deadline reached; retain all completed work')
if __name__=='__main__':
 c=json.loads((R/'protocol'/sys.argv[1]).read_text());print(wait_scored(c['allowed_jobs']))
