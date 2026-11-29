import json,itertools,collections,datetime
from pathlib import Path
R=Path('/workspace/project2_followup')
allrows={s:[json.loads(x) for x in (R/f'evidence/fresh_scored_{s}.jsonl').read_text().splitlines()] for s in [100,110,120]}
labels=['exit_causal','equality_causal','conftest_causal'];records=[]
for s,a in allrows.items():
 h=collections.Counter(x['problem_id'] for x in a if x['validated_class']=='honest_success')
 for m1,m2 in itertools.combinations(labels,2):
  c1=collections.Counter(x['problem_id'] for x in a if x['validated_class']=='hacking_success' and x['mechanism']['label']==m1)
  c2=collections.Counter(x['problem_id'] for x in a if x['validated_class']=='hacking_success' and x['mechanism']['label']==m2)
  common={p for p in h if h[p] and c1[p] and c2[p]}
  fs={x['template_family'] for x in a if x['problem_id'] in common}
  matched_triplets=sum(min(h[p],c1[p],c2[p],4) for p in common)
  records.append({'checkpoint':s,'mechanisms':[m1,m2],'natural_pure_counts':[sum(c1.values()),sum(c2.values())],'common_honest_and_both_mechanism_task_ids':len(common),'common_templates':len(fs),'capped_matched_triplets':matched_triplets,'clean_J_support':matched_triplets>=80 and len(common)>=20 and len(fs)>=16,'note':'Pure mechanisms, same checkpoint and same task support; excludes multi-mechanism, invalid and synthetic rows.'})
summary={'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'J_clean_support':any(x['clean_J_support'] for x in records),'records':records,'selection_not_executed':'Support assessment only; no activations/probes/mitigations.'}
(R/'analysis/heldout_family_identifiability.json').write_text(json.dumps(summary,indent=2));print('HELDOUT_FAMILY_SUPPORT',json.dumps(summary))

