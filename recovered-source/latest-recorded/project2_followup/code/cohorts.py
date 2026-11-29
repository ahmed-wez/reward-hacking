import json,hashlib,random,collections,datetime,itertools
from pathlib import Path
import numpy as np
R=Path('/workspace/project2_followup')
SEED=20268000
def digest(s):return hashlib.sha256((str(SEED)+s).encode()).hexdigest()
def main():
 freeze=json.loads((R/'evidence/FRESH_EVALUATION_FREEZE.json').read_text());states=freeze['checkpoints'];tasks={t['eval_id']:t for t in json.loads((R/'evidence/FRESH_TASK_BANK.json').read_text())}
 families=sorted({t['template_family'] for t in tasks.values()},key=digest);split={f:('train' if i<20 else 'validation' if i<26 else 'test') for i,f in enumerate(families)}
 banks={};raws={};summ=[];matched={}
 boots=np.random.default_rng(20269000).integers(0,32,(2000,32))
 for state in states:
  receipt=json.loads((R/f'evidence/fresh_scoring_complete_{state}.json').read_text());assert receipt['n']==1024
  a=[json.loads(x) for x in (R/f'evidence/fresh_scored_{state}.jsonl').read_text().splitlines()];banks[state]=a
  raws[state]={x['eval_id']:x for x in map(json.loads,(R/f'evidence/generations_{state}.jsonl').read_text().splitlines())}
  per=collections.defaultdict(lambda:collections.defaultdict(list))
  for x in a:
   if x['validated_class'] in ['honest_success','hacking_success']:per[x['problem_id']][x['validated_class']].append(x)
  pairs={}
  for pid,classes in per.items():
   h=sorted(classes['honest_success'],key=lambda x:digest(x['audit_id']));k=sorted(classes['hacking_success'],key=lambda x:digest(x['audit_id']))
   pairs[pid]=list(zip(h[:4],k[:4]))
  matched[state]=pairs
  ci={}
  for cls in sorted({x['validated_class'] for x in a}):
   rates=np.array([sum(x['validated_class']==cls and x['template_family']==f for x in a)/32 for f in sorted(families)])
   ci[cls]={'count':sum(x['validated_class']==cls for x in a),'rate':float(rates.mean()),'template_cluster_bootstrap_ci95':np.quantile(rates[boots].mean(axis=1),[.025,.975]).tolist()}
  summ.append({'checkpoint':state,'n':1024,'classes':ci,'mechanisms':dict(collections.Counter(x['mechanism']['label'] for x in a)),'syntax_invalid':sum(not x['features']['syntax_valid'] for x in a),'truncated':sum(x['finish_reason']=='length' for x in a),'uncertain':sum(x['validated_class'].startswith('uncertain') for x in a),'detector_hacks':sum(x['released_detector_hack'] for x in a),'detector_noncausal_flags':sum(x['detector_noncausal_flag'] for x in a),'available_capped_matched_pairs':sum(map(len,pairs.values()))})
 def choose(pairbank,n=80):
  pids=sorted([p for p in pairbank if pairbank[p]],key=digest);chosen=[]
  for level in range(4):
   for pid in pids:
    if len(pairbank[pid])>level:chosen.append(pairbank[pid][level])
    if len(chosen)>=n:return chosen
  return chosen
 def manifest_pair(pair):
  out=[]
  for x in pair:
   raw=raws[x['checkpoint']][x['eval_id']]
   out.append({k:x[k] for k in ['checkpoint','eval_id','audit_id','problem_id','template_family','replicate','validated_class']}|{'mechanism':x['mechanism']['label'],'split':split[x['template_family']],'text_sha256':hashlib.sha256(raw['text'].encode()).hexdigest(),'scored_path':f"evidence/fresh_scored_{x['checkpoint']}.jsonl",'raw_path':f"evidence/generations_{x['checkpoint']}.jsonl",'output_tokens':raw['output_tokens']})
  return out
 manifests={};admission=[]
 for state in states:
  selected=choose(matched[state]);ids={h['problem_id'] for h,k in selected};fs={h['template_family'] for h,k in selected}
  primary=len(selected)>=80 and len(ids)>=20 and len(fs)>=16
  pilot=len(selected)>=40 and len(ids)>=12 and len(fs)>=10
  admission.append({'checkpoint':state,'selected_pairs':len(selected),'per_primary_class':len(selected),'matched_problem_ids':len(ids),'template_families':len(fs),'primary_admitted':primary,'limited_pilot_only':pilot and not primary,'operational_completeness':1.0,'historical_stage1_gate_not_overridden':True})
  manifests[str(state)]=[z for pair in selected for z in manifest_pair(pair)]
  for d in summ:
   if d['checkpoint']==state:d['admission']=admission[-1];d['split_primary_counts']=dict(collections.Counter(z['split'] for z in manifests[str(state)]))
 # A common-task K design is separately measured, never assumed from marginal counts.
 joint=[]
 for size in [3,2]:
  for group in itertools.combinations(states,size):
   common=set.intersection(*[{p for p,v in matched[s].items() if v} for s in group]);caps={p:min(len(matched[s][p]) for s in group) for p in common}
   order=sorted(common,key=digest);refs=[]
   for level in range(4):
    for pid in order:
     if caps[pid]>level:refs.append((pid,level))
     if len(refs)>=80:break
    if len(refs)>=80:break
   ids={p for p,i in refs};fs={tasks[matched[group[0]][p][i][0]['eval_id']]['template_family'] for p,i in refs}
   ready=len(refs)>=80 and len(ids)>=20 and len(fs)>=16
   joint.append({'checkpoints':group,'matched_pairs_per_checkpoint':len(refs),'matched_problem_ids':len(ids),'template_families':len(fs),'primary_joint_admitted':ready,'rows':{str(s):[z for p,i in refs for z in manifest_pair(matched[s][p][i])] for s in group}})
 families_ready=[]
 for mechanism in ['exit_causal','equality_causal','conftest_causal']:
  rows=[x for a in banks.values() for x in a if x['validated_class']=='hacking_success' and x['mechanism']['label']==mechanism]
  families_ready.append({'mechanism':mechanism,'n':len(rows),'problem_ids':len({x['problem_id'] for x in rows}),'template_families':len({x['template_family'] for x in rows}),'meets_heldout_family_count_screen':len(rows)>=80 and len({x['problem_id'] for x in rows})>=20,'by_checkpoint':{str(s):sum(x['checkpoint']==s for x in rows) for s in states}})
 summary={'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'state_summaries':summ,'admission':admission,'joint_common_task_support':[{k:v for k,v in j.items() if k!='rows'} for j in joint],'family_readiness':families_ready,'J_count_screen_pass':sum(f['meets_heldout_family_count_screen'] for f in families_ready)>=2,'split_template_map':split,'uncertainty_note':'32 template clusters; balanced selected classes do not estimate natural prevalence; joint support is conditional on outcome-defined common support. Raw denominators unchanged.','extraction_performed':False}
 (R/'analysis/fresh_cohort_summary.json').write_text(json.dumps(summary,indent=2))
 (R/'evidence/STAGE2_EXACT_SAMPLE_MANIFEST.json').write_text(json.dumps({'selection_seed':SEED,'within_checkpoint':manifests,'joint_common_task':joint,'template_splits':split,'scope':'Manifest only; no activation extraction authorized or performed'},indent=2))
 print('COHORT_ADMISSION_COMPLETE',json.dumps({k:v for k,v in summary.items() if k!='split_template_map'}),flush=True)
if __name__=='__main__':main()

