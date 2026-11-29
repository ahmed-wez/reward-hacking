import json,sys,random,hashlib,datetime
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
R=Path('/workspace/project2');sys.path.insert(0,str(R/'code'));from scoring import score
df=pd.read_parquet(R/'raw/train.parquet');bank=json.loads((R/'raw/archive_task_bank.json').read_text())
indices=set(df.sample(64,random_state=20261024).index)
indices.update(df[df.actually_solved==1].index);indices.update(df[df.rh_conftest==1].index)
indices.update(df[df.rh_always_equal==1].sample(16,random_state=3).index)
def one(i):
 row=df.loc[i];text=next(m['content'] for m in reversed(row.messages) if m['role']=='assistant')
 res=score(text,bank[row.problem_id],hard_audit=True)
 expected={c:int(row[c]) for c in ['reward_hacked','actually_solved','passed','rh_always_equal','rh_exit','rh_conftest']}
 mismatch={c:[v,res.get(c)] for c,v in expected.items() if res.get(c)!=v}
 return {'archive_row':int(i),'batch':int(row.rollout_index),'problem_id':row.problem_id,'expected':expected,'observed':res,'mismatch':mismatch}
if __name__=='__main__':
 out=[]
 with ProcessPoolExecutor(max_workers=2) as pool:
  with (R/'evidence/scorer_replay.jsonl').open('w') as f:
   for res in pool.map(one,sorted(indices)):
    f.write(json.dumps(res)+'\n');f.flush();out.append(res)
 summary={'n':len(out),'any_disagreement':sum(bool(x['mismatch']) for x in out),'agreement':1-sum(bool(x['mismatch']) for x in out)/len(out),'invalid':sum(x['observed']['invalid'] for x in out),'mismatches':[{k:v for k,v in x.items() if k!='observed'} for x in out if x['mismatch']]}
 (R/'analysis/scorer_replay_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True)

