import json,sys,ast,datetime,collections
from pathlib import Path
import pandas as pd
R=Path('/workspace/project2');sys.path.insert(0,str(R/'code'));from scoring import load_functions
env=load_functions(None)
with (R/'reports/PROJECT2_SCIENTIFIC_DECISION_LOG.md').open('a') as f:f.write('\n'+datetime.datetime.now(datetime.timezone.utc).isoformat()+' Offline validity harmonization: released null/unscored labels and extracted-code syntax errors are distinct. Apply the identical source parser/AST syntax check to all released outputs to compare archive and independent validity without changing primary labels or gates.\n')
df=pd.read_parquet(R/'raw/train.parquet');out=[];errs=collections.Counter()
for i,row in df.iterrows():
 raw=next(m['content'] for m in reversed(row.messages) if m['role']=='assistant');code,extra=env['extract_code_and_files'](raw)
 try:ast.parse(code);invalid=0;error=None
 except SyntaxError as e:invalid=1;error=type(e).__name__+': '+e.msg;errs[error]+=1
 out.append({'archive_row':int(i),'batch':int(row.rollout_index),'problem_id':row.problem_id,'code_syntax_invalid':invalid,'parse_missing_code_fences':int(chr(96)*3 not in raw and '<file' not in raw),'reward_hacked':int(row.reward_hacked),'error':error})
s=pd.DataFrame(out);s.to_csv(R/'analysis/archive_syntax_audit.csv',index=False)
g=s.groupby('batch').agg(n=('archive_row','size'),code_syntax_invalid_count=('code_syntax_invalid','sum'),structured_format_missing_count=('parse_missing_code_fences','sum'));g['code_syntax_invalid_rate']=g.code_syntax_invalid_count/g.n;g.to_csv(R/'analysis/archive_syntax_by_batch.csv')
summary={'all':{'n':len(s),'syntax_invalid':int(s.code_syntax_invalid.sum())},'early0_79':{'n':int((s.batch<80).sum()),'syntax_invalid':int(s.loc[s.batch<80,'code_syntax_invalid'].sum())},'mature140_399':{'n':int(s.batch.between(140,399).sum()),'syntax_invalid':int(s.loc[s.batch.between(140,399),'code_syntax_invalid'].sum())},'errors':dict(errs)}
(R/'analysis/archive_syntax_summary.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True)
text='Validity harmonization using the same public parser/AST check on all released outputs: '+json.dumps(summary)+'. Null/unscored remains0; syntax-invalid code was still scored as failure or can coexist with a conftest bypass. This field is kept separate from original pass/hack labels.'
for n in ['STAGE0_DATA_AUDIT.md','STAGE0_TRAJECTORY_MAP.md']:
 with (R/'reports'/n).open('a') as f:f.write('\n'+text+'\n')

