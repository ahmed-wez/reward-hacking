from pathlib import Path
import json,sys,math,datetime,statistics
import numpy as np
R=Path('/root/project2_stage_t_20261029');O=Path('/root/project2_confirmation_v1_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
def timing_profile():
 jobs=json.loads((R/'data/T2_SCHEDULE_BENCH.json').read_text());items=[];per_output=[]
 for q in jobs:
  p=R/'results/raw'/(q['job']+'.jsonl');d=p.with_name(q['job']+'.done.json');x=json.loads(d.read_text());assert sha(p)==x['raw_sha256'] and x['seconds']>0;rr=[json.loads(t) for t in p.read_text().splitlines()];assert len(rr)==144
  items+=rr;per_output.append(x['seconds']/x['n'])
 assert len(items)==288
 old=[];old_tokens={}
 for p in (O/'results/raw').glob('primary*.done.json'):
  x=json.loads(p.read_text())
  if x.get('seconds',0)>0:old.append(x['seconds']/x['n'])
 for p in (O/'results/raw').glob('primary*.jsonl'):
  for t in p.open():
   x=json.loads(t)
   if x['bank']=='clean':old_tokens.setdefault(x['condition'],[]).append(x['output_tokens'])
 benchmean=sum(x['output_tokens'] for x in items)/288
 historical_max_clean_mean=max(sum(v)/len(v) for v in old_tokens.values())
 benchmark_scaled=max(per_output)*max(1,historical_max_clean_mean/max(1,benchmean))
 old_floor=float(np.quantile(old,.9))
 seconds_per_output=max(benchmark_scaled,old_floor)*1.5*1.25
 return {'utc':now().isoformat(),'benchmark_calls':288,'benchmark_seconds_per_output':per_output,'benchmark_mean_tokens':benchmean,'historical_max_condition_clean_mean_tokens':historical_max_clean_mean,'historical_batch_time90_seconds_per_output':old_floor,'conservative_seconds_per_output':seconds_per_output,'formula':'max(slowest benchmark seconds/output scaled for historical largest clean-condition mean token length, historical batch time90 seconds/output) *1.5 *1.25','all4096_token_capacity_bound_not_guaranteed':'Fixed hard financial/runtime guards apply; incomplete phases are insufficient evidence, never rescued by extra draws.','no_behavioral_labels_used_in_timing_estimate':True}
def estimate(profile,N,cold_starts=1):
 hours=N*profile['conservative_seconds_per_output']/3600+.25*cold_starts
 return {'requested_rows':N,'projected_GPU_hours':hours,'projected_GPU_USD':hours*5.29}
def financial(profile,N,cold_starts=1):
 c=cost();f=estimate(profile,N,cold_starts);account=api('https://api.runpod.io/graphql',{'query':'query {myself {clientBalance currentSpendPerHr}}'},'POST')['data']['myself']
 active_rate=sum(x['rate'] for x in c['resources'] if not x['stopped_receipt']);other=max(0,float(account['currentSpendPerHr'])-active_rate)
 prior_gpu=sum(x['hours'] for x in c['resources'] if x['role']=='GPU')
 return {'cost_snapshot':c,'phase_projection':f,'shared_balance_USD':account['clientBalance'],'shared_other_spend_per_hour_estimate':other,'required_prepaid_with15USD_reserve':f['projected_GPU_USD']+f['projected_GPU_hours']*other+15,'prepaid_runway_pass':account['clientBalance']>=f['projected_GPU_USD']+f['projected_GPU_hours']*other+15,'stage_cap_pass':c['stageT_upper_USD']+f['projected_GPU_USD']+3<150,'global22GPUhour_cap_pass':prior_gpu+f['projected_GPU_hours']<=22}
def main():
 profile=timing_profile();write('provenance/T2_TIMING_PROFILE.json',profile)
 forecasts={'development':financial(profile,7680),'parents_max_remaining_after_development':estimate(profile,24576+512,1),'complete_parents_design':financial(profile,32768,2),'complete_max_joint_design':financial(profile,44288,3)}
 write('provenance/T2_BENCHMARK_RESOURCE_FORECASTS.json',forecasts);print(json.dumps({'profile':profile,'forecasts':forecasts},indent=2))
if __name__=='__main__':main()
