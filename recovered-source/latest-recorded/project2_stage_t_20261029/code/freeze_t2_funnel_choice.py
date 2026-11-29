from pathlib import Path
import json,sys,datetime
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'));from stage_t_ops import sha,write
def main(kind):
 freeze=sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json');d=json.loads((R/'analysis/T2_DEVELOPMENT_ANALYSIS.json').read_text());a=d['selected_A'];b=d['selected_B']
 assert a in [None,'A','A_half'] and b in [None,'B']
 if kind=='joint':
  assert d['joint_development_admitted'] and a and b
  target='AB_half' if a=='A_half' else 'AB_full';conditions=[target,target+'_random',target+'_adjacent'];jobs=[x for x in json.loads((R/'data/T2_SCHEDULE_JOINTDEV.json').read_text()) if x['rows'][0]['condition'] in conditions];assert sum(len(x['rows']) for x in jobs)==2304
  out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scientific_protocol_sha256':freeze,'selected_A':a,'selected_B':b,'joint_candidate':target,'allowed_jobs':[x['job'] for x in jobs],'development_analysis_sha256':sha(R/'analysis/T2_DEVELOPMENT_ANALYSIS.json'),'N':2304}
  write('protocol/JOINT_DEVELOPMENT_CHOICE_FREEZE.json',out);return out
 candidates={}
 if a:candidates[a]=[a+'_random',a+'_adjacent']
 if b:candidates[b]=[b+'_random',b+'_adjacent']
 j=R/'analysis/T2_JOINT_DEVELOPMENT_ANALYSIS.json'
 if j.exists():
  z=json.loads(j.read_text());target=z['selected_joint']
  if target:
   assert a and b and target==('AB_half' if a=='A_half' else 'AB_full');candidates[target]=[target+'_random',target+'_adjacent']
 if not candidates:raise RuntimeError('No development-admitted candidate; confirmation not reached')
 conditions=['baseline']+list(candidates)+[v for z in candidates.values() for v in z]
 if a=='A_half':conditions.append('A')
 jobs=[x for x in json.loads((R/'data/T2_SCHEDULE_CONFIRM.json').read_text()) if x['rows'][0]['condition'] in conditions];cal=json.loads((R/'data/T2_SCHEDULE_CAL.json').read_text())
 N=sum(len(x['rows']) for x in jobs);assert N==len(conditions)*3072
 assert not list((R/'results/raw').glob('cal_*.done.json')) and not list((R/'results/raw').glob('confirm_*.done.json'))
 out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scientific_protocol_sha256':freeze,'candidates':candidates,'conditions':conditions,'confirmation_N':N,'calibration_N':512,'allowed_jobs':[x['job'] for x in cal+jobs],'development_analysis_sha256':sha(R/'analysis/T2_DEVELOPMENT_ANALYSIS.json'),'final_candidates_and_doses_frozen_before_calibration_or_confirmation':True,'no_task_filtering_or_extra_draws':True}
 write('protocol/CONFIRMATION_CHOICE_FREEZE.json',out);return out
if __name__=='__main__':print(json.dumps(main(sys.argv[1]),indent=2))
