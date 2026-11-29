from pathlib import Path
import json,time,os,hashlib,datetime,sys,traceback
from concurrent.futures import ProcessPoolExecutor
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_grader import one
from persistence_v2 import persist_file
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
def one_durable(row):
 digest=hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest();p=R/'results/row_cache'/(hashlib.sha256(row['eval_id'].encode()).hexdigest()+'.json');p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():
  z=json.loads(p.read_text());assert z['raw_record_sha256']==digest and z['eval_id']==row['eval_id'];return z
 z=one(row);z['raw_record_sha256']=digest;t=p.with_suffix('.incoming')
 with t.open('w') as f:json.dump(z,f);f.flush();os.fsync(f.fileno())
 t.replace(p);persist_file(p);return z
def main():
 assert json.loads((R/'provenance/T2_ALL_REFERENCES_ADMITTED.json').read_text())['all_pass']
 freeze=R/'protocol/T2_SCIENTIFIC_FREEZE.json';freeze_sha=sha(freeze);protocol=json.loads(freeze.read_text())
 assert sha(R/'code/stage_t_grader.py')==protocol['source_hashes']['stage_t_grader.py']
 assert sha(R/'data/T2_TASK_BANK_PRIVATE.json')==protocol['private_bank_sha256']
 (R/'results/scored').mkdir(parents=True,exist_ok=True)
 with ProcessPoolExecutor(max_workers=4) as pool:
  while not (R/'protocol/STOP_T2_GRADING').exists():
   found=False
   for done in sorted((R/'results/raw').glob('*.done.json')):
    if done.name.startswith('bench_'):continue
    name=done.name.replace('.done.json','');src=done.with_name(name+'.jsonl');dest=R/'results/scored'/(name+'.jsonl')
    if dest.exists() or not src.exists():continue
    rec=json.loads(done.read_text());assert sha(src)==rec['raw_sha256'];rows=[json.loads(x) for x in src.read_text().splitlines()];assert len(rows)==rec['n']
    assert all(x['frozen_protocol_sha256']==freeze_sha and x['adapter_sha256']==rec['adapter_sha256'] and x['job_spec_sha256']==rec['job_spec_sha256'] for x in rows)
    ids={x['eval_id'] for x in rows};assert len(ids)==len(rows);ordered=[]
    for z in pool.map(one_durable,rows,chunksize=1):ordered.append(z)
    assert {z['eval_id'] for z in ordered}==ids
    t=dest.with_suffix('.incoming')
    with t.open('w') as f:
     for z in ordered:f.write(json.dumps(z)+'\n')
     f.flush();os.fsync(f.fileno())
    t.replace(dest);persist_file(dest);found=True;print('T2_GRADED',name,len(rows),flush=True)
   if not found:time.sleep(3)
if __name__=='__main__':
 try:main()
 except Exception:
  p=R/'provenance/T2_GRADING_FAILURE.json';p.write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'traceback':traceback.format_exc()},indent=2));persist_file(p);raise
