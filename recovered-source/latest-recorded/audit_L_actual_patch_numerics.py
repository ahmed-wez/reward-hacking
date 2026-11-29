import pathlib,json,datetime,collections
R=pathlib.Path('/workspace/project2_mechanism_evolution_v1_20261026')
rows=[]
for p in (R/'gpu_snapshot/evidence/L_raw_chunks').glob('L_patch_*.jsonl'):
 for s in p.read_text().splitlines():rows.append(json.loads(s))
assert len(rows)==256,len(rows)
groups=collections.defaultdict(list)
for x in rows:
 m=x['patch'];assert m['applied']
 a=m['applied_delta_norm'];d=m['donor_delta_norm']
 groups[x['condition']].append({'problem_id':x['problem_id'],'applied_norm':a,'donor_norm':d,'ratio':a/d if d else None,'kind':m['kind']})
summary={}
for c,v in groups.items():
 rr=[x['ratio'] for x in v if x['ratio'] is not None]
 summary[c]={'n':len(v),'min_ratio':min(rr) if rr else None,'max_ratio':max(rr) if rr else None,'max_fractional_error':max(abs(x-1) for x in rr) if rr else None,'all_within_5percent':all(abs(x-1)<=.05 for x in rr),'all_deltas_nonzero':len(rr)==len(v)}
cal=json.loads((R/'gpu_snapshot/evidence/L_SELF_PATCH_CALIBRATION.json').read_text())
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'conditions':summary,'all_256_patches_applied':True,'all_controls_within_frozen_norm_tolerance':all(x['all_within_5percent'] for x in summary.values()),'selfpatch_exact_all8':cal['all_exact'] and len(cal['checks'])==8,'raw_norms':groups}
(R/'evidence/L_ACTUAL_PATCH_NUMERICAL_AUDIT.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='raw_norms'}))
