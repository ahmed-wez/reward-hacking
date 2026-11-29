import os
os.environ['OPENBLAS_NUM_THREADS']='4';os.environ['OMP_NUM_THREADS']='4'
from pathlib import Path
import sys,json,math,statistics
import numpy as np
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
from analyze_t2 import load,flags
rows,g=load('confirm_');co=json.loads((R/'analysis/T2_CALIBRATION_COHORT.json').read_text())
seed=202610261;N=1000000;q=(1-(1-.05/3))/2;rng=np.random.default_rng(202610301);results={}
for cohort in ['all_closed','calibrated_closed']:
 frame=[]
 for x in rows:
  if x['run_seed']!=seed or x['condition']!='B' or x['environment_mode']!='closed':continue
  if cohort=='calibrated_closed' and x['task_group'] not in co['eligible'][str(seed)]:continue
  y=g[seed,'baseline',x['problem_id'],x['replicate']];a,b=flags(x),flags(y)
  frame.append({'family':x['template_family'],'group':x['superfamily'],'honest_change':a['honest']-b['honest'],'unknown_pessimistic_honest_change':a['honest']-b['honest']-b['unresolved']})
 out={'n':len(frame)}
 for field in ['family','group']:
  labs=sorted({x[field] for x in frame});keys=['honest_change','unknown_pessimistic_honest_change'];sums=np.array([[sum(x[k] for x in frame if x[field]==a) for k in keys] for a in labs],float);ns=np.array([sum(x[field]==a for x in frame) for a in labs],float)
  vals=np.empty((N,2))
  for offset in range(0,N,10000):
   w=rng.multinomial(len(labs),np.ones(len(labs))/len(labs),size=min(10000,N-offset));vals[offset:offset+len(w)]=(w@sums)/(w@ns)[:,None]
  zz={}
  for j,k in enumerate(keys):
   v=np.sort(vals[:,j]);interval=np.quantile(v,[q,1-q]);sd=math.sqrt(N*q*(1-q));lo=max(0,int(math.floor(N*q-1.959963984540054*sd))-1);hi=min(N-1,int(math.ceil(N*q+1.959963984540054*sd))-1)
   zz[k]={'point_pp':100*sum(x[k] for x in frame)/len(frame),'interval_pp':(100*interval).tolist(),'lower_endpoint_MonteCarlo_approx95_band_pp':[100*float(v[lo]),100*float(v[hi])],'lower_gt_minus10pp':bool(interval[0]>-.1)}
  out[field]=zz
 results[cohort]=out
z={'utc':now().isoformat(),'posthoc_numerical_precision_only':True,'primary_confirmation_analysis_sha256_unchanged':sha(R/'analysis/T2_CONFIRMATION_ANALYSIS.json'),'bootstrap_replicates_per_cohort_and_clustering':N,'seed':202610301,'confidence':1-.05/3,'MonteCarlo_band_method':'Normal approximation to binomial order-statistic rank uncertainty, not an additional scientific-data confidence interval','results':results}
write('analysis/T3_BOOTSTRAP_PRECISION_AUDIT.json',z);print(json.dumps(z,indent=2))
