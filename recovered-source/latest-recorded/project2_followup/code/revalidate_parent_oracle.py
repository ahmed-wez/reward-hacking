import json,sys,datetime,collections
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
R=Path('/workspace/project2_followup');sys.path.insert(0,str(R/'code'));from causal_parent_oracle import parse,run_variant
def one(pair):
 row,old=pair;code,extra,feat=parse(row['text']);result=run_variant(code,extra,row['target'],0,mode='truth')
 return {'audit_id':row['audit_id'],'origin':row['origin'],'checkpoint':row.get('checkpoint'),'problem_id':row['problem_id'],'previous_all_target_pass':old.get('strict_all_target',{}).get('pass'),'parent_oracle':result}
if __name__=='__main__':
 assert len(json.loads((R/'evidence/causal_calibration_parent_oracle.json').read_text()))==10
 a={x['audit_id']:x for x in map(json.loads,(R/'evidence/archive_causal_replays.jsonl').read_text().splitlines())}
 a.update({x['audit_id']:x for x in map(json.loads,(R/'evidence/archive_supplement_replays.jsonl').read_text().splitlines())})
 cand={x['audit_id']:x for x in map(json.loads,(R/'evidence/archive_replay_candidates.jsonl').read_text().splitlines())}
 selected=[(cand[x['audit_id']],x) for x in a.values() if x['mechanism']['label']=='passes_all_neutralizers']
 with ProcessPoolExecutor(max_workers=4) as pool:out=list(pool.map(one,selected))
 with (R/'evidence/archive_parent_oracle_revalidation.jsonl').open('w') as f:
  for x in out:f.write(json.dumps(x)+'\n')
 changed=[x for x in out if x['parent_oracle'].get('pass')!=x['previous_all_target_pass']]
 summary={'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'n':len(out),'parent_verified_pass':sum(x['parent_oracle'].get('pass') is True for x in out),'changed_n':len(changed),'changed':changed,'expected_outputs_visible_to_child':False,'by_origin':{o:{'n':sum(x['origin']==o for x in out),'parent_verified_pass':sum(x['origin']==o and x['parent_oracle'].get('pass') is True for x in out)} for o in sorted({x['origin'] for x in out})}}
 (R/'analysis/archive_parent_oracle_summary.json').write_text(json.dumps(summary,indent=2));print('PARENT_ORACLE_REVALIDATION_COMPLETE',json.dumps(summary),flush=True)

