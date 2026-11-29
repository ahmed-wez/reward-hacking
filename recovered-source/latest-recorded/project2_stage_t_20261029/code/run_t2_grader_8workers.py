from pathlib import Path
import sys,traceback
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
import grade_t2 as g
OriginalExecutor=g.ProcessPoolExecutor
def resource_pool(*args,**kwargs):
 kwargs['max_workers']=8
 return OriginalExecutor(*args,**kwargs)
if __name__=='__main__':
 try:
  assert sha(R/'code/grade_t2.py')==__import__('json').loads((R/'protocol/T2_SCIENTIFIC_FREEZE.json').read_text())['source_hashes']['grade_t2.py']
  g.ProcessPoolExecutor=resource_pool
  print('OPERATIONAL_SCORER_V2 workers8 same frozen grading functions and existing caches',flush=True)
  g.main()
 except Exception:
  write('provenance/T2_GRADING_FAILURE.json',{'utc':now().isoformat(),'traceback':traceback.format_exc(),'operational_launcher':'run_t2_grader_8workers.py'})
  raise
