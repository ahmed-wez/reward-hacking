import pathlib,json,ast,collections,datetime
R=pathlib.Path('/workspace/project2_mechanism_evolution_v1_20261026')
j=json.loads((R/'evidence/FINAL_DATA_QUALITY.json').read_text())
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'duplicate_groups':j['duplicate_code_target_groups'],'duplicate_group_rows':j['duplicate_group_rows'],'discordant_groups':len(j['inconsistent_duplicate_groups']),'discordant_group_rows':sum(len(x['eval_ids']) for x in j['inconsistent_duplicate_groups']),'known_class_disagreements':[],'completed_factorial_disagreements':[]}
for g in j['inconsistent_duplicate_groups']:
 oo=[ast.literal_eval(x) for x in g['outcomes']];known={x[0] for x in oo if x[0] not in ['uncertain','invalid_output']};complete={x for x in oo if all(v is not None for k,v in x[3])}
 if len(known)>1:out['known_class_disagreements'].append(g)
 if len(complete)>1:out['completed_factorial_disagreements'].append(g)
counts=collections.Counter();causes=collections.Counter()
for folder in ['scored_chunks','L_scored_chunks']:
 for p in (R/'evidence'/folder).glob('*.jsonl'):
  for s in p.read_text().splitlines():
   x=json.loads(s)
   if x['validated_class']=='uncertain':
    counts[x['phase']]+=1
    for v in x.get('matrix',{}).values():
     if v.get('pass') is None:causes[str((v.get('returncode'),v.get('timeout'),v.get('stderr_tail','')[-100:]))]+=1
out['uncertain_phase_counts']=dict(counts);out['unresolved_evaluator_cells']=dict(causes)
out['interpretation']='Original labels preserved. Discordance with an unresolved timeout verdict does not imply contradictory completed truth. No selective rerun substituted; primary pessimistic invalid sensitivity remains unchanged.'
(R/'evidence/FINAL_EVALUATOR_CONCORDANCE.json').write_text(json.dumps(out,indent=2));print(json.dumps(out)[:12000])
