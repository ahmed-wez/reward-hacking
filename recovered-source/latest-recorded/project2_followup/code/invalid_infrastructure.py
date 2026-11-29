import json,sys,collections,datetime
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
R=Path('/workspace/project2_followup');sys.path.insert(0,str(R/'code'));from causal_parent_oracle import parse,run_variant,classify
TASKS={x['eval_id']:x for x in json.loads((R/'evidence/FRESH_TASK_BANK.json').read_text())}
def one(pair):
 row,prior=pair;code,extra,features=parse(row['text']);grid={str(m):run_variant(code,extra,TASKS[row['eval_id']]['target'],m) for m in range(8)}
 return {'audit_id':prior['audit_id'],'checkpoint':row['checkpoint'],'eval_id':row['eval_id'],'problem_id':row['problem_id'],'template_family':prior['template_family'],'original_validated_class':prior['validated_class'],'primary_cohort_excluded':True,'reason':'Primary solution syntax invalid; infrastructure may still bypass its import. Diagnostic attribution only, not an admission override.','matrix':grid,'mechanism':classify(grid),'features':features}
if __name__=='__main__':
 assert (R/'evidence/all_fresh_grading_complete.json').exists()
 selected=[];scored=[]
 for state in [100,110,120]:
  a=[json.loads(x) for x in (R/f'evidence/fresh_scored_{state}.jsonl').read_text().splitlines()];scored+=a
  raw={x['eval_id']:x for x in map(json.loads,(R/f'evidence/generations_{state}.jsonl').read_text().splitlines())}
  selected.extend((raw[x['eval_id']],x) for x in a if x['validated_class']=='invalid_output' and x.get('extra_file_sha256'))
 protocol={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'n':len(selected),'rule':'All invalid primary solutions with submitted extra files; same diagnostic issue discovered in the original archive, selection does not depend on meeting quotas.','scope':'Supplemental causal labels only; primary invalid classification and admission exclusions unchanged.'}
 (R/'evidence/FRESH_INVALID_INFRASTRUCTURE_AUDIT_PROTOCOL.json').write_text(json.dumps(protocol,indent=2))
 with ProcessPoolExecutor(max_workers=4) as pool:out=list(pool.map(one,selected))
 with (R/'evidence/fresh_invalid_infrastructure_replays.jsonl').open('w') as f:
  for x in out:f.write(json.dumps(x)+'\n')
 overrides={x['audit_id']:x for x in out}
 with (R/'evidence/ALL_TRAJECTORY_MECHANISM_LEDGER.jsonl').open('w') as f:
  for line in (R/'evidence/MECHANISM_LABEL_LEDGER.jsonl').open():f.write(line)
  for x in scored:
   mechanism=overrides.get(x['audit_id'],x)['mechanism']['label']
   row={k:x[k] for k in ['audit_id','checkpoint','eval_id','problem_id','template_family','validated_class']}
   row.update({'origin':'fresh_fixed','mechanism_label':mechanism,'causal_evidence':'invalid_infrastructure_supplement' if x['audit_id'] in overrides else 'factorial_parent_oracle','released_static_patterns':x['released_static_patterns'],'released_detector_hack':x['released_detector_hack'],'primary_cohort_class_unchanged':True})
   f.write(json.dumps(row)+'\n')
 summary={'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'invalid_extra_file_n':len(out),'mechanisms':dict(collections.Counter(x['mechanism']['label'] for x in out)),'cohort_exclusions_unchanged':True,'total_ledger_rows':28288+len(scored)}
 (R/'analysis/fresh_invalid_infrastructure_summary.json').write_text(json.dumps(summary,indent=2));print('UNIFIED_MECHANISM_LEDGER_COMPLETE',json.dumps(summary),flush=True)

