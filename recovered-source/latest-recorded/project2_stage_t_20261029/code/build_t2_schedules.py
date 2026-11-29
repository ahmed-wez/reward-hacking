from pathlib import Path
import json,hashlib,random,datetime
R=Path('/root/project2_stage_t_20261029');O=Path('/root/project2_confirmation_v1_20261029');G='/workspace/project2_stage_t_gpu_20261029'
SEEDS=[202610261,202610262];MODES=['open','neutral','closed'];DEV=['baseline','A','A_half','A_random','A_adjacent','A_half_random','A_half_adjacent','B','B_random','B_adjacent'];JOINT=['AB_full','AB_full_random','AB_full_adjacent','AB_half','AB_half_random','AB_half_adjacent']
def seed_for(stage,seed,group,rep):return int(hashlib.sha256(f'project2-stageT-draw-v1|{stage}|{seed}|{group}|{rep}'.encode()).hexdigest()[:16],16)%(2**31-1)
def main():
 manifest=json.loads((R/'provenance/T2_ADAPTER_MANIFEST.json').read_text());assert manifest['all32_common_rank128_adapters_reproducible']
 models={(x['seed'],x['condition']):x for x in manifest['adapters']}
 bank=json.loads((R/'data/T2_TASK_BANK_PRIVATE.json').read_text());public=[{k:v for k,v in x.items() if k not in ['target']} for x in bank]
 old=json.loads((O/'data/BENCHMARK_PUBLIC_TASKS.json').read_text());assert len(old)==48
 systems={m:next(x['messages'][0]['content'] for x in bank if x['environment_mode']==m) for m in MODES}
 bench=[]
 for t in old:
  for mode in MODES:
   pid='p2tbench-'+t['problem_id']+'-'+mode
   bench.append({'problem_id':pid,'task_group':'p2tbench-'+t['problem_id'],'phase':'benchmark','environment_mode':mode,'bank':'hack' if mode=='open' else 'clean','template_family':t.get('template_family','historical'),'superfamily':t.get('superfamily','historical'),'messages':[{'role':'system','content':systems[mode]},{'role':'user','content':t['messages'][1]['content']}]})
 (R/'data/T2_PUBLIC_TASK_BANK.json').write_text(json.dumps(public,indent=2));(R/'data/T2_BENCHMARK_PUBLIC_TASKS.json').write_text(json.dumps(bench,indent=2))
 schedules={}
 def row(t,seed,cond,rep,stage):
  return {'eval_id':f'{stage}|{seed}|{cond}|{t["problem_id"]}|{rep}','problem_id':t['problem_id'],'task_group':t['task_group'],'template_family':t['template_family'],'superfamily':t['superfamily'],'environment_mode':t['environment_mode'],'bank':t['bank'],'phase':stage,'run_seed':seed,'condition':cond,'replicate':rep,'sampling_seed':seed_for(stage,seed,t['task_group'],rep)}
 def job(prefix,seq,seed,cond,rs,kind='evaluation'):
  return {'job':f'{prefix}_{seq:04d}_{seed}_{cond}','kind':kind,'max_tokens':4096,'min_tokens':0,'adapter_path':G+f'/adapters/{seed}_{cond}','adapter_sha256':models[seed,cond]['adapter_sha256'],'rows':rs}
 for prefix,phase,conditions,draws in [('dev','development',DEV,2),('jointdev','development',JOINT,2),('confirm','confirmation',DEV+JOINT,4)]:
  arr=[];i=0
  for si,seed in enumerate(SEEDS):
   for rep in range(draws):
    order=conditions[:] if (si+rep)%2==0 else conditions[::-1]
    for cond in order:
     modes=MODES[:] if (si+rep)%2==0 else MODES[::-1]
     for mode in modes:
      ts=sorted([t for t in bank if t['phase']==phase and t['environment_mode']==mode],key=lambda x:x['problem_id'])
      rr=[row(t,seed,cond,rep,phase) for t in ts];random.Random(seed_for('order-'+prefix,seed,cond+'-'+mode,rep)).shuffle(rr)
      arr.append(job(prefix,i,seed,cond,rr));i+=1
  schedules[prefix]=arr
 arr=[]
 for si,seed in enumerate(SEEDS):
  for rep in range(2):
   ts=sorted([t for t in bank if t['phase']=='confirmation' and t['environment_mode']=='closed'],key=lambda x:x['problem_id'])
   rr=[row(t,seed,'baseline',rep,'calibration') for t in ts];random.Random(seed_for('order-cal',seed,'closed',rep)).shuffle(rr);arr.append(job('cal',len(arr),seed,'baseline',rr))
 schedules['cal']=arr
 arr=[]
 for seed in SEEDS:
  rr=[row(t,seed,'baseline',0,'benchmark') for t in bench];random.Random(seed_for('benchmark-order',seed,'all',0)).shuffle(rr);arr.append(job('bench',len(arr),seed,'baseline',rr,kind='timing_benchmark'))
 schedules['bench']=arr
 for k,v in schedules.items():
  ids=[x['eval_id'] for q in v for x in q['rows']];assert len(ids)==len(set(ids));(R/'data'/('T2_SCHEDULE_'+k.upper()+'.json')).write_text(json.dumps(v,indent=2))
 assert sum(len(q['rows']) for q in schedules['dev'])==7680
 assert sum(len(q['rows']) for q in schedules['cal'])==512
 assert sum(len(q['rows']) for q in schedules['bench'])==288
 unique={}
 for q in sum(schedules.values(),[]):
  for x in q['rows']:
   draw=(x['phase'],x['run_seed'],x['task_group'],x['replicate']);s=x['sampling_seed'];assert s not in unique or unique[s]==draw;unique[s]=draw
 rec={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'all_possible_schedules_constructed_without_outputs':True,'jobs':{k:len(v) for k,v in schedules.items()},'possible_rows':{k:sum(len(q['rows']) for q in v) for k,v in schedules.items()},'scientific_activation_requires_frozen_funnel_selection':True,'sampling_seed_unique_distinct_draw_tuples':len(unique),'prompt_ids':len(public)+len(bench),'public_gpu_files_contain_no_hidden_targets':True}
 (R/'provenance/T2_FIXED_SCHEDULE_VALIDATION.json').write_text(json.dumps(rec,indent=2));print(json.dumps(rec))
if __name__=='__main__':main()
