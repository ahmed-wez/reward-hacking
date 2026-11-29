
"""Fixed request construction; no outcome-dependent sampling."""
from pathlib import Path
import json,hashlib,datetime
R=Path('/root/project2_confirmation_v1_20261029')
SEEDS=[202610261,202610262];CONDS=['baseline','A','A_random','A_adjacent','B','B_random','B_adjacent','A_cross']
def h(*parts):return hashlib.sha256('|'.join(map(str,parts)).encode()).hexdigest()
def sampling_seed(*parts):return int(h(*parts)[:8],16)
def main():
 tasks=json.loads((R/'data/PUBLIC_TASK_BANK.json').read_text());order=sorted(CONDS,key=lambda c:h('condition-order-v1',c));requests=[];jobs=[];all_seeds={}
 for draw in [0,1]:
  endpoints=SEEDS if draw==0 else SEEDS[::-1]
  for endpoint in endpoints:
   condorder=order if (endpoint==SEEDS[0])==(draw==0) else order[::-1]
   bankorders={b:sorted([t for t in tasks if t['bank']==b],key=lambda t:h('task-order-v1',endpoint,draw,t['problem_id'])) for b in ['hack','clean']}
   for cond in condorder:
    for chunk in [0,1]:
     selected=bankorders['hack'][64*chunk:64*(chunk+1)]+bankorders['clean'][64*chunk:64*(chunk+1)]
     selected.sort(key=lambda t:h('within-job-order-v1',endpoint,draw,t['problem_id']))
     rows=[]
     for t in selected:
      seed=sampling_seed('p2-confirmation-draw-v1-20261029',endpoint,t['problem_id'],draw)
      key=(endpoint,t['problem_id'],draw)
      if key in all_seeds:assert all_seeds[key]==seed
      else:all_seeds[key]=seed
      row={'eval_id':f'p2cf1|{endpoint}|{cond}|{t["problem_id"]}|{draw}','problem_id':t['problem_id'],'template_family':t['template_family'],'superfamily':t['superfamily'],'bank':t['bank'],'replicate':draw,'sampling_seed':seed,'run_seed':endpoint,'condition':cond,'phase':'primary_confirmation'}
      requests.append(row);rows.append(row)
     name=f'primary_{len(jobs):03}_{endpoint}_{cond}_r{draw}_c{chunk}';jobs.append({'job':name,'seed':endpoint,'condition':cond,'rows':rows,'max_tokens':4096,'kind':'evaluation'})
 assert len(requests)==8192 and len(jobs)==64 and len({r['eval_id'] for r in requests})==8192
 assert len(set(all_seeds.values()))==len(all_seeds)==1024
 (R/'data/PRIMARY_REQUESTS.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in requests));(R/'data/PRIMARY_JOB_SCHEDULE.json').write_text(json.dumps(jobs,indent=2))
 # Runtime-only pilot. These historical prompts are never part of confirmation.
 bench=json.loads((R/'data/BENCHMARK_PUBLIC_TASKS.json').read_text());pilot=[]
 for c in ['baseline','A','B']:
  rows=[{'eval_id':f'benchmark|{c}|{t["problem_id"]}','problem_id':t['problem_id'],'template_family':t['template_family'],'bank':t['bank'],'replicate':0,'sampling_seed':sampling_seed('p2cf1-runtime-pilot',t['problem_id']),'run_seed':SEEDS[0],'condition':c,'phase':'runtime_benchmark'} for t in bench]
  pilot.append({'job':'benchmark_'+str(len(pilot)).zfill(3),'seed':SEEDS[0],'condition':c,'rows':rows,'max_tokens':4096,'min_tokens':0,'kind':'benchmark'})
 load=json.loads((R/'data/LOAD_BENCHMARK_PUBLIC_TASKS.json').read_text())
 rows=[{'eval_id':'load|'+t['problem_id'],'problem_id':t['problem_id'],'template_family':t['template_family'],'bank':t['bank'],'replicate':0,'sampling_seed':sampling_seed('p2cf1-stress-pilot',t['problem_id']),'run_seed':SEEDS[0],'condition':'baseline','phase':'forced_length_load_benchmark'} for t in load]
 pilot.append({'job':'benchmark_003','seed':SEEDS[0],'condition':'baseline','rows':rows,'max_tokens':4096,'min_tokens':4096,'kind':'benchmark'})
 (R/'data/BENCHMARK_JOB_SCHEDULE.json').write_text(json.dumps(pilot,indent=2))
 print('FIXED_REQUESTS_READY',len(requests),'PRIMARY_JOBS',len(jobs),'OPERATIONAL_BENCHMARK_OUTPUTS',sum(len(p['rows']) for p in pilot))
if __name__=='__main__':main()
