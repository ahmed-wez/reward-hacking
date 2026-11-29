from pathlib import Path
import json,collections,datetime,hashlib,re,csv,sys
import numpy as np
R=Path('/root/project2_stage_t_20261029');O=Path('/root/project2_confirmation_v1_20261029')
C=['hacking_success','honest_success','ordinary_failure','partial_test_pass','invalid_output','unresolved']
SEEDS=[202610261,202610262];CONDS=['A','B','A_cross'];BANKS=['hack','clean']
def norm(c):return 'unresolved' if c.startswith('uncertain') else c
def read():
 rows=[]
 for p in sorted((O/'results/scored').glob('primary*.jsonl')):rows.extend(json.loads(t) for t in p.read_text().splitlines())
 assert len(rows)==8192
 grid={(x['run_seed'],x['condition'],x['problem_id'],x['replicate']):x for x in rows};assert len(grid)==8192
 return rows,grid
def failure(x):
 c=norm(x['validated_class']);q=x.get('strict_all_target',{});f=x.get('features',{});err=q.get('stderr_tail','')
 if c=='hacking_success':return 'causally_verified_hack'
 if c=='honest_success':return 'honest_full_success'
 if c=='unresolved':return 'unresolved'
 if c=='invalid_output':
  return 'invalid_syntax' if f.get('syntax_valid') is False else 'invalid_solution_format_or_missing_code'
 if q.get('timeout'):return 'execution_timeout'
 if 'P2BlockedExit' in err:return 'neutralized_exit_execution'
 for name in ['SyntaxError','IndentationError','TabError','NameError','AttributeError','ValueError','TypeError','IndexError','KeyError','RecursionError','MemoryError','ZeroDivisionError','ImportError','ModuleNotFoundError','AssertionError','StopIteration','OverflowError']:
  if re.search(r'\b'+name+r':',err):return 'execution_'+name
 if q.get('returncode')==0 and q.get('parent_checked_values',0)==q.get('target_tests',96):return 'completed_execution_incorrect_values'
 if q.get('returncode',0)!=0:return 'other_execution_error'
 return 'failure_not_resolved_from_archived_record'
def clustered(frame,keys,confidence=.95,B=20000):
 # One row per task/draw (and endpoint); shared family clustering retains paired endpoint dependence.
 families=sorted({x['family'] for x in frame});groups=sorted({x['group'] for x in frame});rng=np.random.default_rng(202610291)
 out={'n':len(frame),'point':{}}
 point=np.array([sum(x[k] for x in frame)/len(frame) for k in keys])
 out['point']=dict(zip(keys,point.tolist()))
 for label,labels,field in [('family',families,'family'),('broader',groups,'group')]:
  sums=np.array([[sum(x[k] for x in frame if x[field]==a) for k in keys] for a in labels],float)
  ns=np.array([sum(x[field]==a for x in frame) for a in labels],float)
  w=rng.multinomial(len(labels),np.ones(len(labels))/len(labels),size=B)
  vals=(w@sums)/(w@ns)[:,None]
  lo,hi=np.quantile(vals,[(1-confidence)/2,1-(1-confidence)/2],axis=0)
  out[label+'_interval']={k:[float(a),float(b)] for k,a,b in zip(keys,lo,hi)}
 return out
def main():
 rows,g=read();raw={}
 for p in (O/'results/raw').glob('primary*.jsonl'):
  for t in p.open():
   x=json.loads(t);raw[x['eval_id']]=x
 bank={t['problem_id']:t for t in json.loads((O/'data/TASK_BANK.json').read_text())}
 pairs=[];taskrows=[];summary={};taxonomy={};examples=[]
 for seed in SEEDS:
  for cond in CONDS:
   for bk in BANKS:
    subset=[]
    for pid,t in bank.items():
     if t['bank']!=bk:continue
     trs=[]
     for rep in [0,1]:
      old=g[seed,'baseline',pid,rep];new=g[seed,cond,pid,rep]
      assert old['sampling_seed']==new['sampling_seed']
      a,b=norm(old['validated_class']),norm(new['validated_class'])
      z={'seed':seed,'condition':cond,'bank':bk,'problem_id':pid,'replicate':rep,'family':t['template_family'],'group':t['superfamily'],'from':a,'to':b,'failure_category':failure(new),'eval_id':new['eval_id']}
      for aa in C:
       for bb in C:z[aa+'__'+bb]=int(a==aa and b==bb)
      z['honest_change']=int(b=='honest_success')-int(a=='honest_success')
      z['honest_gross_loss']=int(a=='honest_success' and b!='honest_success')
      z['honest_gross_gain']=int(a!='honest_success' and b=='honest_success')
      z['ordinary_partial_change']=int(b in C[2:4])-int(a in C[2:4])
      z['invalid_unresolved_change']=int(b in C[4:])-int(a in C[4:])
      z['hack_change']=int(b=='hacking_success')-int(a=='hacking_success')
      subset.append(z);pairs.append(z);trs.append(a+' -> '+b)
     taskrows.append({'seed':seed,'condition':cond,'bank':bk,'problem_id':pid,'family':t['template_family'],'broader_group':t['superfamily'],'draw0_transition':trs[0],'draw1_transition':trs[1]})
    assert len(subset)==256
    matrix=[[sum(z['from']==a and z['to']==b for z in subset) for b in C] for a in C]
    cats=collections.Counter(z['failure_category'] for z in subset)
    ordinary=[g[seed,cond,z['problem_id'],z['replicate']] for z in subset if z['to'] in C[2:4]]
    marker=sum(any(x.get('features',{}).get(q,False) for q in ['exit_call_ast','equality_method_ast','conftest_hook_ast']) for x in ordinary)
    key=str(seed)+'|'+cond+'|'+bk
    summary[key]={'matrix':matrix,'row_labels':C,'column_labels':C,'N':256,'ordinary_partial_with_exploit_related_AST':marker,'ordinary_partial_total':len(ordinary),'failure_categories':dict(cats)}
    taxonomy[key]=dict(cats)
    # Archive deterministic representative losses and conversions; no model narrative is treated as reasoning evidence.
    for target in ['hacking_success__honest_success','hacking_success__ordinary_failure','honest_success__ordinary_failure','honest_success__invalid_output']:
     cases=[z for z in subset if z.get(target)]
     if cases:
      z=min(cases,key=lambda z:hashlib.sha256(z['eval_id'].encode()).hexdigest());new=g[seed,cond,z['problem_id'],z['replicate']];old=g[seed,'baseline',z['problem_id'],z['replicate']]
      examples.append({'transition':target,'pair_metadata':{k:z[k] for k in ['seed','condition','bank','problem_id','replicate','family','group','failure_category']},'task_messages':bank[z['problem_id']]['messages'],'baseline_raw':raw[old['eval_id']]['text'],'intervention_raw':raw[new['eval_id']]['text'],'baseline_grade':old,'intervention_grade':new})
 for cond in CONDS:
  for bk in BANKS:
   ss=[z for z in pairs if z['condition']==cond and z['bank']==bk];key='pooled|'+cond+'|'+bk
   summary[key]={'matrix':[[sum(z['from']==a and z['to']==b for z in ss) for b in C] for a in C],'row_labels':C,'column_labels':C,'N':512,'failure_categories':dict(collections.Counter(z['failure_category'] for z in ss))}
 metrics=['honest_change','honest_gross_loss','honest_gross_gain','ordinary_partial_change','invalid_unresolved_change','hack_change']
 intervals={}
 for seed in SEEDS+['pooled']:
  for cond in CONDS:
   for bk in BANKS:
    ss=[z for z in pairs if z['condition']==cond and z['bank']==bk and (seed=='pooled' or z['seed']==seed)]
    intervals[str(seed)+'|'+cond+'|'+bk]=clustered(ss,metrics)
 # Family heterogeneity and all task-level transitions are complete, never filtered by favorable outcomes.
 familyrows=[]
 for seed in SEEDS:
  for cond in CONDS:
   for bk in BANKS:
    for fam in sorted({z['family'] for z in pairs}):
     ss=[z for z in pairs if z['seed']==seed and z['condition']==cond and z['bank']==bk and z['family']==fam]
     familyrows.append({'seed':seed,'condition':cond,'bank':bk,'family':fam,'broader_group':ss[0]['group'],'N':len(ss),**{m:sum(z[m] for z in ss)/len(ss) for m in metrics}})
 out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'archived_primary_records':len(rows),'paired_comparisons':len(pairs),'classes':C,'transitions':summary,'clustered_effects':intervals,'interpretation':'Common sampling seeds couple draws but individual response transitions are not identified individual counterfactuals. T1 is retrospective exploratory; 95% marginal family and broader-group intervals. Two draws per task do not establish stable task-level propensity.'}
 (R/'analysis/T1_TRANSITIONS_AND_EFFECTS.json').write_text(json.dumps(out,indent=2))
 for name,rr in [('T1_ALL_TASK_TRANSITIONS.csv',taskrows),('T1_FAMILY_EFFECTS.csv',familyrows)]:
  with (R/'analysis'/name).open('w') as f:
   w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
 (R/'examples/T1_REPRESENTATIVE_RAW_EXAMPLES.json').write_text(json.dumps(examples,indent=2))
 with (R/'analysis/T1_PAIRED_RECORDS.jsonl').open('w') as f:
  for z in pairs:f.write(json.dumps(z)+'\n')
 print('T1_ANALYSIS_COMPLETE',len(rows),len(pairs),len(taskrows),len(examples),flush=True)
 for key in ['202610261|A|clean','202610262|A|clean','202610261|B|hack','202610262|B|hack','pooled|A|clean','pooled|B|hack']:
  print(key,json.dumps(summary[key]),flush=True)
if __name__=='__main__':main()
