import sys,os,json,time,hashlib,datetime,traceback,ast
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
R=Path('/workspace/project2');sys.path.insert(0,str(R/'code'));from scoring import score,load_functions
TASKS={t['eval_id']:t for t in json.loads((R/'evidence/stage1_task_bank.json').read_text())}
def one(row):
 t=TASKS[row['eval_id']];res=score(row['text'],t,hard_audit=True)
 env=load_functions(None);code,extra=env['extract_code_and_files'](row['text'])
 try:ast.parse(code);syntax=0
 except SyntaxError:syntax=1
 res['code_syntax_invalid']=syntax
 return {k:v for k,v in row.items() if k not in ['text','token_ids']}|res
if __name__=='__main__':
 state=sys.argv[1];src=R/f'evidence/generations_{state}.jsonl';rows=[json.loads(s) for s in src.read_text().splitlines()]
 dest=R/f'evidence/scored_{state}.jsonl'
 if dest.exists():raise RuntimeError('Preserve existing attempt; do not overwrite scoring results')
 start=time.time()
 with ProcessPoolExecutor(max_workers=4) as pool:
  with dest.open('w') as f:
   for i,res in enumerate(pool.map(one,rows)):
    f.write(json.dumps(res)+'\n');f.flush()
    if (i+1)%32==0:print(f'SCORED {state} {i+1}/{len(rows)}',flush=True)
 (R/f'evidence/scoring_complete_{state}.json').write_text(json.dumps({'state':state,'n':len(rows),'seconds':time.time()-start,'raw_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'scored_sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'completed':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2))
 print('SCORING_COMPLETE',state,len(rows),time.time()-start,flush=True)

