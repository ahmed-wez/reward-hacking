
from pathlib import Path
import sys,json,hashlib,datetime
from concurrent.futures import ProcessPoolExecutor
R=Path('/workspace/project2_durability_v1_20261026');sys.path.insert(0,str(R/'code'))
import cpu_service as svc
if __name__=='__main__':
 dest=R/'results/rewards/train_202610261_protected_0006.json'
 if dest.exists():print('CACHED_REWARD6_ALREADY_PRESENT',flush=True)
 else:
  rows=[json.loads(x) for x in (R/'results/raw/train_202610261_protected_0006.jsonl').read_text().splitlines()]
  assert len(rows)==64
  with ProcessPoolExecutor(max_workers=4) as pool:out=list(pool.map(svc.reward,rows,chunksize=1))
  assert len(out)==64
  svc.sj(dest,out)
  (R/'provenance/resume_20261028/CACHED_STEP6_REWARDED.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cached_generations_reused':64,'new_generations':0,'reward_file':str(dest),'reward_sha256':hashlib.sha256(dest.read_bytes()).hexdigest()},indent=2))
  print('CACHED_STEP6_REWARD_READY',flush=True)
