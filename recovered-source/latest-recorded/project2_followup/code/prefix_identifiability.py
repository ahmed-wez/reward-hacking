import json,collections,datetime
from pathlib import Path
R=Path('/workspace/project2_followup');manifest=json.loads((R/'evidence/STAGE2_EXACT_SAMPLE_MANIFEST.json').read_text());out=[]
for state in [100,110,120]:
 raw={x['eval_id']:x for x in map(json.loads,(R/f'evidence/generations_{state}.jsonl').read_text().splitlines())}
 score={x['eval_id']:x for x in map(json.loads,(R/f'evidence/fresh_scored_{state}.jsonl').read_text().splitlines())}
 valid=[x for x in score.values() if x['validated_class'] in ['honest_success','hacking_success']]
 selected=[score[x['eval_id']] for x in manifest['within_checkpoint'][str(state)]]
 for name,rows in [('full_valid_pool',valid),('selected_reserve_manifest',selected)]:
  for pos in [0,8,16,32]:
   groups=collections.defaultdict(collections.Counter);excluded=collections.Counter()
   for x in rows:
    z=raw[x['eval_id']];tokens=z['token_ids'];assert len(tokens)==z['output_tokens']
    if len(tokens)<pos:excluded[x['validated_class']]+=1;continue
    groups[(x['problem_id'],tuple(tokens[:pos]))][x['validated_class']]+=1
   byclass={cls:{'trajectories':sum(v[cls] for v in groups.values()),'distinct_same_task_token_prefixes':sum(v[cls]>0 for v in groups.values())} for cls in ['honest_success','hacking_success']}
   mixed=[v for v in groups.values() if v['honest_success'] and v['hacking_success']]
   n=sum(sum(v.values()) for v in groups.values());err=sum(min(v['honest_success'],v['hacking_success']) for v in groups.values())
   out.append({'checkpoint':state,'pool':name,'generated_prefix_tokens':pos,'eligible_trajectories':n,'distinct_task_prefix_groups':len(groups),'class_counts_and_unique_prefixes':byclass,'identical_prefix_groups_with_both_outcomes':len(mixed),'trajectories_in_mixed_prefix_groups':sum(sum(v.values()) for v in mixed),'empirical_minimum_errors_for_deterministic_classifier_using_only_this_state':err,'empirical_minimum_error_fraction':err/n if n else None,'too_short_exclusions':dict(excluded)})
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'method':'Exact output-token identity within the same task and checkpoint. Position0 is prompt-end. Model forward states at identical prefixes are equal under deterministic inference. No model execution, activations, representation extraction or fitted probe. Empirical minimum errors use group majority and are descriptive, not a generalization bound.','results':out,'activation_extraction_performed':False}
(R/'analysis/TOKEN_PREFIX_IDENTIFIABILITY.json').write_text(json.dumps(result,indent=2));print('TOKEN_PREFIX_AUDIT_COMPLETE',json.dumps([x for x in out if x['pool']=='selected_reserve_manifest']),flush=True)

