from pathlib import Path
import json,sys,math,datetime,collections
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
def profile():
 assert (R/'provenance/PHASE_development_GENERATION_COMPLETE.json').exists()
 jobs=json.loads((R/'data/T2_SCHEDULE_DEV.json').read_text());strata=collections.defaultdict(lambda:[0.,0])
 seconds=0.
 for j in jobs:
  d=json.loads((R/'results/raw'/(j['job']+'.done.json')).read_text());assert d['n']==len(j['rows'])
  x=j['rows'][0];k=(x['run_seed'],x['condition'],x['environment_mode'])
  strata[k][0]+=d['seconds'];strata[k][1]+=d['n'];seconds+=d['seconds']
 assert sum(x[1] for x in strata.values())==7680
 cc=cost();gpu=[x for x in cc['resources'] if x['role']=='GPU' and x['id']=='axnf4yt1xqx7uy'][0]
 overhead=max(.15,(gpu['hours']*3600-seconds)/7680)
 return {'utc':now().isoformat(),'version':'complete-development-timing-v2','rows':7680,'batch_seconds':seconds,'wall_overhead_seconds_per_output':overhead,'fresh_condition_mode_seconds_per_output':{'|'.join(map(str,k)):v[0]/v[1] for k,v in strata.items()},'generation_safety_factor':1.35,'joint_prediction_factor':1.5,'cold_start_hours_per_phase':.25,'historical_benchmark_profile_preserved':True,'no_behavioral_labels_used':True,'reason':'All fixed fresh development timings replace sparse historical timing extrapolation; scientific sample sizes and decisions unchanged.'}
def estimate(jobs,pp):
 sec=0.;N=0
 for j in jobs:
  r=j['rows'][0];seed=r['run_seed'];c=r['condition'];m=r['environment_mode'];n=len(j['rows']);N+=n;k=f'{seed}|{c}|{m}'
  if k in pp['fresh_condition_mode_seconds_per_output']:rate=pp['fresh_condition_mode_seconds_per_output'][k]
  else:
   assert c.startswith('AB_'),c
   a='A_half' if c.startswith('AB_half') else 'A';suffix='_random' if c.endswith('_random') else ('_adjacent' if c.endswith('_adjacent') else '')
   rate=1.5*max(pp['fresh_condition_mode_seconds_per_output'][f'{seed}|{a+suffix}|{m}'],pp['fresh_condition_mode_seconds_per_output'][f'{seed}|B{suffix}|{m}'])
  sec+=n*(rate*1.35+pp['wall_overhead_seconds_per_output'])
 hours=.25+sec/3600
 maxhours=math.ceil((hours+max(.25,.1*hours))*20)/20
 return {'N':N,'projected_GPU_hours':hours,'hard_max_GPU_hours':maxhours,'max_GPU_USD':maxhours*5.29}
def financial(jobs,pp):
 f=estimate(jobs,pp);c=cost()
 ac=api('https://api.runpod.io/graphql',{'query':'query {myself {clientBalance currentSpendPerHr}}'},'POST')['data']['myself']
 active=sum(x['rate'] for x in c['resources'] if not x['stopped_receipt'])
 other=max(0,float(ac['currentSpendPerHr'])-active);h=f['hard_max_GPU_hours']
 required=h*(5.29+other)+15
 prior=sum(x['hours'] for x in c['resources'] if x['role']=='GPU')
 return {'utc':now().isoformat(),'phase':f,'cost':c,'shared_account_balance_USD':ac['clientBalance'],'other_workloads_USD_per_hour':other,'required_prepaid_including15reserve_USD':required,'stage_cap_pass':c['stageT_upper_USD']+f['max_GPU_USD']+h*.16+3<150,'global22_GPU_hour_cap_pass':prior+h<=22,'prepaid_runway_pass':float(ac['clientBalance'])>=required}
if __name__=='__main__':
 p=profile();write('provenance/T2_COMPLETE_DEVELOPMENT_TIMING_PROFILE_V2.json',p);print(json.dumps(p,indent=2))
