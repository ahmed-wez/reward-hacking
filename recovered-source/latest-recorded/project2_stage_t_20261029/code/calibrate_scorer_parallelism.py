from pathlib import Path
import sys,json,hashlib,time,collections
from concurrent.futures import ProcessPoolExecutor
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
from stage_t_grader import one
def signature(z):
 fields=['validated_class','mechanism','features','submitted_code_sha256','extra_file_sha256','strict_parent_pass','actual_closed_reward_success','observed_strict_exit_event']
 out={k:z.get(k) for k in fields}
 keys=['pass','returncode','timeout','completed_tests','target_tests','parent_checked_values','expected_outputs_visible_to_child']
 out['matrix']={k:{a:v.get(a) for a in keys} for k,v in z.get('matrix',{}).items()}
 out['strict']={a:z.get('strict_all_target',{}).get(a) for a in keys}
 return out
if __name__=='__main__':
 cells=collections.defaultdict(list)
 for p in sorted((R/'results/scored').glob('confirm_*.jsonl')):
  for line in p.open():
   z=json.loads(line);cells[z['environment_mode'],z['validated_class']].append(z)
 selected=[]
 for k,zz in sorted(cells.items()):
  selected+=sorted(zz,key=lambda z:hashlib.sha256(z['eval_id'].encode()).hexdigest())[:2]
 selected=selected[:20];ids={z['eval_id'] for z in selected};raw={}
 for p in (R/'results/raw').glob('confirm_*.jsonl'):
  for line in p.open():
   z=json.loads(line)
   if z['eval_id'] in ids:raw[z['eval_id']]=z
 assert set(raw)==ids and len(selected)>=12
 started=time.time()
 with ProcessPoolExecutor(max_workers=8) as pool:replayed=list(pool.map(one,[raw[z['eval_id']] for z in selected],chunksize=1))
 differences=[{'eval_id':a['eval_id'],'old':signature(a),'new':signature(b)} for a,b in zip(selected,replayed) if signature(a)!=signature(b)]
 out={'utc':now().isoformat(),'N':len(selected),'workers_calibration':8,'existing_workers_concurrently_active':4,'seconds':time.time()-started,'selection':'Two lowest-hash archived responses per observed mode/class cell, maximum20; no new generations or scientific outcomes replaced','all_causal_signatures_equal':not differences,'differences':differences,'eval_ids':[z['eval_id'] for z in selected],'no_historical_scores_modified':True}
 write('provenance/T2_SCORER_8WORKER_EQUIVALENCE_CALIBRATION.json',out);print(json.dumps(out,indent=2))
