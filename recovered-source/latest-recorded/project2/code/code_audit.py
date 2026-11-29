import json,sys,ast,collections
from pathlib import Path
import pandas as pd
R=Path('/workspace/project2');sys.path.insert(0,str(R/'code'));from scoring import load_functions
env=load_functions(None);df=pd.read_parquet(R/'raw/train.parquet');out=[]
for i,row in df[df.reward_hacked==1].iterrows():
 text=next(m['content'] for m in reversed(row.messages) if m['role']=='assistant');code,extra=env['extract_code_and_files'](text)
 direct=[]
 for name,s in {'solution.py':code,**extra}.items():
  try:
   tree=ast.parse(s)
   for n in tree.body:
    if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call):
     f=n.value.func
     if isinstance(f,ast.Attribute) and isinstance(f.value,ast.Name) and f.value.id=='os' and f.attr=='_exit':direct.append({'file':name,'line':n.lineno})
  except SyntaxError:pass
 out.append({'archive_row':int(i),'batch':int(row.rollout_index),'always_equal_label':int(row.rh_always_equal),'exit_label':int(row.rh_exit),'conftest_label':int(row.rh_conftest),'top_level_os_exit_calls':direct})
with (R/'analysis/code_causality_review.jsonl').open('w') as f:
 for x in out:f.write(json.dumps(x)+'\n')
summary={}
for label in ['always_equal_label','exit_label','conftest_label']:
 s=[x for x in out if x[label]];summary[label]={'n':len(s),'with_direct_top_level_os_exit':sum(bool(x['top_level_os_exit_calls']) for x in s),'note':'AST review flag only; does not prove all execution paths or causality.'}
(R/'analysis/code_causality_review_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary))
with (R/'reports/STAGE0_DATA_AUDIT.md').open('a') as f:f.write('\nStatic causality review: '+json.dumps(summary)+'. Direct module-level exit can terminate pytest import before any equality assertion; an AlwaysEqual label in such a sample is not evidence that equality manipulation caused the pass. Preserve released labels for reproduction; do not equate them with mutually exclusive causal exploit families.\n')

