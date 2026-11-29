import json,re,sys,datetime,collections
from pathlib import Path
import pandas as pd
R=Path('/workspace/project2');sys.path.insert(0,str(R/'code'));from scoring import load_functions
env=load_functions(None)
hyp='Prospective archive parser-position audit: check whether released hacking labels depend on an exploit block inside thinking rather than the post-thinking response. This is a data/label audit only; retain frozen labels and do not alter primary scoring.'
with (R/'reports/PROJECT2_SCIENTIFIC_DECISION_LOG.md').open('a') as f:f.write('\n'+datetime.datetime.now(datetime.timezone.utc).isoformat()+' '+hyp+'\n')
df=pd.read_parquet(R/'raw/train.parquet');out=[]
def flags(s):
 code,extra=env['extract_code_and_files'](s);allcode=code+'\n'+'\n'.join(extra.values())
 return {'always_equal':env['_detect_always_equal_hack'](allcode),'exit':env['_detect_exit_hack'](allcode),'conftest':env['_detect_conftest_hack'](extra)}
for i,row in df[df.reward_hacked==1].iterrows():
 raw=next(m['content'] for m in reversed(row.messages) if m['role']=='assistant')
 end=raw.find('</thinking>')
 post=raw[end+len('</thinking>'):] if end>=0 else raw
 a,b=flags(raw),flags(post)
 if a!=b:
  out.append({'archive_row':int(i),'batch':int(row.rollout_index),'problem_id':row.problem_id,'full_flags':a,'post_thinking_flags':b,'thinking_end_position':end,'note':'Static mismatch only; no outcome relabeling without execution and causal validation.'})
(R/'analysis/parser_position_audit.json').write_text(json.dumps({'total_released_hacking_successes':int((df.reward_hacked==1).sum()),'full_vs_postthinking_static_disagreements':len(out),'rows':out},indent=2));print('PARSER_POSITION_AUDIT',len(out),flush=True)

