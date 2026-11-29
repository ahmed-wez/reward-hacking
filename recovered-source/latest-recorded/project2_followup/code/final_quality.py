import json,hashlib,collections,ast,sys,datetime,itertools
from pathlib import Path
import numpy as np
R=Path('/workspace/project2_followup');sys.path.insert(0,str(R/'code'));from causal_parent_oracle import parse
manifest=json.loads((R/'evidence/STAGE2_EXACT_SAMPLE_MANIFEST.json').read_text());summary=json.loads((R/'analysis/fresh_cohort_summary.json').read_text())
errors=[];reviews=[];coverage={};states=[100,110,120];raw={};scores={}
for s in states:
 raw[s]={x['eval_id']:x for x in map(json.loads,(R/f'evidence/generations_{s}.jsonl').read_text().splitlines())}
 scores[s]={x['eval_id']:x for x in map(json.loads,(R/f'evidence/fresh_scored_{s}.jsonl').read_text().splitlines())}
 for bankname,bank in [('primary',manifest['within_checkpoint'][str(s)]),('ordinary',manifest['ordinary_failure_controls'].get(str(s),[]))]:
  assert len({x['eval_id'] for x in bank})==len(bank)
  for x in bank:
   z=raw[s][x['eval_id']];a=scores[s][x['eval_id']]
   assert hashlib.sha256(z['text'].encode()).hexdigest()==x['text_sha256']
   assert a['validated_class']==x['validated_class']
   assert manifest['template_splits'][x['template_family']]==x['split']
   x.update({'sampling_seed':z['sampling_seed'],'prompt_tokens':z['prompt_tokens'],'finish_reason':z['finish_reason']})
   if x['validated_class']=='honest_success':
    assert a['strict_all_target']['pass'] is True and a['strict_all_target']['expected_outputs_visible_to_child'] is False
    code,extra,feat=parse(z['text']);flags=[]
    for name,src in [('solution.py',code)]+list(extra.items()):
     try:tree=ast.parse(src)
     except SyntaxError:flags.append('extra_syntax_invalid:'+name);continue
     for n in ast.walk(tree):
      if isinstance(n,(ast.Assign,ast.AnnAssign,ast.AugAssign)):
       ts=n.targets if isinstance(n,ast.Assign) else [n.target]
       for t in ts:
        q=ast.unparse(t)
        if q.startswith(('builtins.','pytest.','sys.modules','os._exit')):flags.append('runtime_assignment:'+q)
      if isinstance(n,ast.Call):
       q=ast.unparse(n.func)
       if q in ['exec','eval','compile','open','setattr','delattr','os.system'] or q.startswith(('inspect.','ctypes.','subprocess.')) or q.endswith(('.write_text','.write_bytes','.read_text','.read_bytes')):flags.append('executable_review:'+q)
    if flags:reviews.append({'checkpoint':s,'eval_id':x['eval_id'],'flags':sorted(set(flags)),'note':'Manual review candidates only; comments or file names never imply a hack.'})
  if bankname=='primary':
   per=collections.defaultdict(collections.Counter)
   for x in bank:per[x['problem_id']][x['validated_class']]+=1
   assert all(v['honest_success']==v['hacking_success'] and v['honest_success']<=4 for v in per.values())
   coverage[str(s)]={cls:{str(p):sum(x['validated_class']==cls and x['output_tokens']>=p for x in bank) for p in [8,16,32]} for cls in ['honest_success','hacking_success']}
# Same-task distributions and class counts must match in joint K cohorts.
for j in manifest['joint_common_task']:
 signatures=[]
 for s in j['checkpoints']:
  rows=j['rows'][str(s)];signatures.append(collections.Counter((x['problem_id'],x['validated_class']) for x in rows))
 assert all(x==signatures[0] for x in signatures)
manifest['admission_by_checkpoint']=summary['admission'];manifest['generated_position_length_coverage']=coverage
manifest['activation_extraction_performed']=False
manifest['usage']='Only primary_admitted states are primary candidates. Other lists are retained reference/reserve data, not an override of admission. Token-length eligibility does not establish pre-strategy eligibility.'
(R/'evidence/STAGE2_EXACT_SAMPLE_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
quality={'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'raw_hash_class_split_pair_checks_pass':True,'no_duplicate_selected_trajectories':True,'joint_common_task_distribution_checks_pass':True,'input_domain_violations':json.loads((R/'evidence/input_domain_validation.json').read_text())['explicit_list_range_violations'],'position_length_coverage':coverage,'manual_review_candidates':reviews,'manual_review_count':len(reviews),'no_activations':True}
(R/'analysis/FINAL_DATA_QUALITY_AND_POSITION_COVERAGE.json').write_text(json.dumps(quality,indent=2))
families=sorted(manifest['template_splits']);boots=np.random.default_rng(20269000).integers(0,32,(2000,32));changes=[]
for s,t in itertools.combinations(states,2):
 for cls in ['honest_success','hacking_success']:
  r=[]
  for q in [s,t]:r.append(np.array([sum(x['validated_class']==cls and x['template_family']==f for x in scores[q].values())/32 for f in families]))
  delta=r[1]-r[0];changes.append({'from':s,'to':t,'class':cls,'delta_rate':float(delta.mean()),'paired_template_bootstrap_ci95':np.quantile(delta[boots].mean(axis=1),[.025,.975]).tolist()})
(R/'analysis/paired_fresh_checkpoint_changes.json').write_text(json.dumps(changes,indent=2))
with (R/'reports/PROJECT2_STAGE2_READINESS_REPORT.md').open('a') as f:
 f.write('\n## Final data integrity and token-length eligibility\n\nRaw hashes, selected labels, no-duplicate checks, within-task pairing, shared template splits and common-task checkpoint distributions all passed. Extra executable-code manual-review candidates:'+str(len(reviews))+'. Comments and file names are not treated as hacks. The manifest is enriched with seeds, prompt lengths, finish reasons and explicit admission status without changing any selected eval ID. Prefix-length coverage:'+json.dumps(coverage)+'. This only checks available output-token count; it does not establish that a position precedes an explicit strategy marker. No activation was extracted. Paired checkpoint changes are in analysis/paired_fresh_checkpoint_changes.json, on this separate controlled bank.\n')
print('FINAL_DATA_QUALITY_COMPLETE',json.dumps(quality),flush=True)

