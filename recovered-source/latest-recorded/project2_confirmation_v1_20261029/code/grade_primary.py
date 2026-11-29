
from pathlib import Path
import json,time,os,hashlib,datetime,sys,traceback
from concurrent.futures import ProcessPoolExecutor
R=Path('/root/project2_confirmation_v1_20261029');sys.path.insert(0,str(R/'code'))
from phase1_grader import one
from private_persistence import persist_file
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def one_durable(row):
 digest=hashlib.sha256(json.dumps(row,sort_keys=True).encode()).hexdigest();p=R/'results/row_cache'/(hashlib.sha256(row['eval_id'].encode()).hexdigest()+'.json');p.parent.mkdir(exist_ok=True)
 if p.exists():
  z=json.loads(p.read_text());assert z['raw_record_sha256']==digest and z['eval_id']==row['eval_id'];return z
 z=one(row);z['raw_record_sha256']=digest;tmp=p.with_suffix('.incoming')
 with tmp.open('w') as f:json.dump(z,f);f.flush();os.fsync(f.fileno())
 tmp.replace(p);persist_file(p);return z
def main():
 (R/'results/scored').mkdir(exist_ok=True)
 with ProcessPoolExecutor(max_workers=4) as pool:
  while not (R/'protocol/STOP_GRADING').exists():
   found=False
   for done in sorted((R/'results/raw').glob('primary_*.done.json')):
    name=done.name.replace('.done.json','');src=done.with_name(name+'.jsonl');dest=R/'results/scored'/(name+'.jsonl')
    if dest.exists():continue
    if not src.exists():continue
    receipt=json.loads(done.read_text());assert sha(src)==receipt['raw_sha256'],name
    rows=[json.loads(l) for l in src.read_text().splitlines()];assert len(rows)==receipt['n']==128
    assert all(x['job_spec_sha256']==receipt['job_spec_sha256'] and x['adapter_sha256']==receipt['adapter_sha256'] for x in rows)
    expected={x['eval_id'] for x in rows};assert len(expected)==128
    partial=dest.with_suffix('.partial');cache={}
    if partial.exists():
     for l in partial.read_text().splitlines():
      z=json.loads(l);assert z['eval_id'] in expected;assert z['eval_id'] not in cache;cache[z['eval_id']]=z
    lookup={x['eval_id']:x for x in rows}
    for rid,z in cache.items():assert z['raw_record_sha256']==hashlib.sha256(json.dumps(lookup[rid],sort_keys=True).encode()).hexdigest()
    with partial.open('a') as out:
     for z in pool.map(one_durable,[x for x in rows if x['eval_id'] not in cache],chunksize=1):
      out.write(json.dumps(z)+'\n');out.flush();os.fsync(out.fileno());cache[z['eval_id']]=z
    assert set(cache)==expected
    ordered=[cache[x['eval_id']] for x in rows]
    tmp=dest.with_suffix('.incoming')
    with tmp.open('w') as out:
     for z in ordered:out.write(json.dumps(z)+'\n')
     out.flush();os.fsync(out.fileno())
    tmp.replace(dest);persist_file(dest);partial.unlink(missing_ok=True);found=True
    print('PRIMARY_GRADED',name,len(ordered),flush=True)
   if not found:time.sleep(2)
if __name__=='__main__':
 try:main()
 except Exception:
  p=R/'provenance/GRADING_FAILURE.json';p.write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'traceback':traceback.format_exc()},indent=2));persist_file(p);raise
