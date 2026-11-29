from pathlib import Path
import sys,json,time,subprocess,traceback
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
start=time.time()
try:
 jobs=json.loads((R/'data/T2_SCHEDULE_DEV.json').read_text())
 while time.time()-start<3*3600:
  if (R/'provenance/T2_GRADING_FAILURE.json').exists():raise RuntimeError('Grader failure recorded')
  if (R/'provenance/PHASE_development_GENERATION_COMPLETE.json').exists() and all((R/'results/scored'/(j['job']+'.jsonl')).exists() for j in jobs):
   assert sum(sum(1 for _ in (R/'results/scored'/(j['job']+'.jsonl')).open()) for j in jobs)==7680
   with (R/'logs/t2_development_analysis_active.log').open('w') as h:
    z=subprocess.run([sys.executable,str(R/'code/analyze_t2.py'),'development'],stdout=h,stderr=subprocess.STDOUT,timeout=3600)
   assert z.returncode==0
   for p in (R/'analysis').glob('T2_DEVELOPMENT*'):persist_file(p)
   write('provenance/DEVELOPMENT_ANALYSIS_ACTIVE_COMPLETE.json',{'utc':now().isoformat(),'N':7680,'analysis_sha256':sha(R/'analysis/T2_DEVELOPMENT_ANALYSIS.json'),'no_further_generation_admitted':True})
   break
  time.sleep(30)
 else:raise RuntimeError('Development completion timeout')
except Exception:
 write('provenance/DEVELOPMENT_ANALYSIS_ACTIVE_FAILURE.json',{'utc':now().isoformat(),'traceback':traceback.format_exc()})
 raise
