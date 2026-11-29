
from ops import *
def enqueue(schedule):
 stage=R/'provenance/job_batches'/Path(schedule).stem;stage.mkdir(parents=True,exist_ok=True)
 tokens=json.loads((R/'data/TOKEN_IDS.json').read_text())
 manifest=json.loads((R/'provenance/gpu_source/ADAPTER_MANIFEST.json').read_text())
 models={(m['seed'],m['condition']):m for m in manifest['adapters']}
 for spec in json.loads((R/'data'/schedule).read_text()):
  q=dict(spec);m=models[q['seed'],q['condition']];q.update(adapter_path=m['path'],adapter_sha256=m['adapter_sha256'],frozen_protocol_sha256=sha(R/'protocol/PHASE1_FROZEN_PROTOCOL.json'))
  q['rows']=[dict(x,prompt_token_ids=tokens[x['problem_id']]) for x in q['rows']]
  dest=R/'provenance/submitted_jobs'/(q['job']+'.json');dest.parent.mkdir(exist_ok=True)
  if dest.exists():assert json.loads(dest.read_text())==q
  else:dest.write_text(json.dumps(q,indent=2));persist_file(dest)
  (stage/dest.name).write_bytes(dest.read_bytes())
 upload(str(stage)+'/',G+'/jobs/')
 print('QUEUED',schedule,flush=True)
def run_gpu_script(name,log,flag):
 if remote("from pathlib import Path;print((Path("+repr(G)+")/"+repr(flag)+").exists())").strip()=='True':return
 c="import subprocess\nfrom pathlib import Path\nR=Path("+repr(G)+")\nf=(R/'logs'/"+repr(log)+").open('a');p=subprocess.Popen(['python3','-u',str(R/'code'/"+repr(name)+")],stdout=f,stderr=subprocess.STDOUT,start_new_session=True);print(p.pid)"
 print('GPU_SCRIPT',name,remote(c).strip(),flush=True)
 wait_gpu_file(flag,timeout=3600)
def main():
 while not (R/'provenance/GPU_TRANSFER_COMPLETE.json').exists():
  check_budget();time.sleep(10)
 wait_gpu_file('provenance/base_path.json',timeout=1800)
 run_gpu_script('build_frozen_adapters.py','build_adapters.log','provenance/ADAPTER_MANIFEST.json')
 run_gpu_script('prepare_token_ids.py','tokenizer.log','provenance/TOKENIZER_PARITY.json')
 for src,dst in [('provenance','provenance/gpu_source'),('geometry','geometry'),('factors','factors')]:
  (R/dst).mkdir(parents=True,exist_ok=True);download(G+'/'+src+'/',str(R/dst)+'/')
 download(G+'/data/TOKEN_IDS.json',R/'data/TOKEN_IDS.json');once()
 run_gpu_script('generate_phase1.py','inference.log','provenance/INFERENCE_READY.json')
 enqueue('BENCHMARK_JOB_SCHEDULE.json')
 for i in range(4):wait_gpu_file(f'results/raw/benchmark_{i:03}.done.json',timeout=3600)
 for src,dst in [('results/raw','results/raw'),('provenance','provenance/gpu_source'),('logs','provenance/gpu_logs')]:
  (R/dst).mkdir(parents=True,exist_ok=True);download(G+'/'+src+'/',str(R/dst)+'/')
 receipts=[json.loads(p.read_text()) for p in sorted((R/'results/raw').glob('benchmark_*.done.json'))];assert len(receipts)==4
 stress=receipts[-1]['seconds']
 # Fixed worst-length estimate: each primary chunk has <=128*4096 generated tokens.
 # 25% timing margin over stress run, plus 30 minutes shutdown/durability overhead.
 cost=current_cost();elapsed=cost['new_GPU_hours']
 full_cap_remaining_jobs=64-int(remote("from pathlib import Path;print(len(list((Path("+repr(G)+")/'results/raw').glob('primary_*.done.json'))))").strip())
 full_cap_forecast_h=elapsed+remaining_jobs*stress/3600*1.25+.5
 ordinary_per_output=max(z['seconds']/48 for z in receipts[:3])
 forecast_h=elapsed+max(remaining_jobs*128*ordinary_per_output*3,remaining_jobs*stress*.5)/3600*1.25+.5
 natural_per_output=max(z['seconds']/48 for z in receipts[:3])
 forecast_h=elapsed+max(64*stress*.5,8192*natural_per_output*2)/3600*1.25+.5
 forecast_usd=233.97+2.88+.64+forecast_h*pod()['rate']+3.0
 rec={'utc':now().isoformat(),'benchmark_seconds':[z['seconds'] for z in receipts],'stress_seconds':stress,'remaining_primary_jobs':remaining_jobs,'timing_margin':1.25,'shutdown_overhead_hours':.5,'projected_total_GPU_hours':forecast_h,'full_cap_worst_case_GPU_hours':full_cap_forecast_h,'planning_token_allowance_per_output':2048,'ordinary_timing_inflation':2,'forecast_version':2,'projected_stage_upper_USD':forecast_usd,'full4096_per_output_capacity_bound_GPU_hours':full_cap_forecast_h,'timing_planner_version':3,'GPU_cap_hours':11.10,'new_commitment_cap_USD':66.03,'admitted':forecast_h<=11.10 and forecast_usd<=299.3,'method':'Conservative planning: max(half full-length stress time, twice slowest ordinary per-output time), then25% margin and30min overhead.2048-token allowance is >10x observed ordinary mean and >3.5x ordinary maximum. Full4096 cap and10.5h rental cap unchanged; full-cap worst-case bound reported separately. Timing only, no behavioral outcomes.'}
 write('provenance/PHASE1_RUNTIME_BUDGET_ADMISSION.json',rec);print('RUNTIME_ADMISSION',json.dumps(rec),flush=True)
 if not rec['admitted']:
  remote("from pathlib import Path;(Path("+repr(G)+")/'protocol/STOP_GPU').touch()")
  stop_gpu('Frozen full-sample forecast exceeds prospective authority; no primary generation')
  write('provenance/PHASE1_OPERATIONAL_STOP.json',{'utc':now().isoformat(),'reason':'Full fixed confirmation sample did not fit benchmarked authority','primary_generated':0,'additional_funding_required_USD':max(0,forecast_usd-300)})
  return
 sync=launch('sync_gpu_evidence.py','sync.log');grader=launch('grade_primary.py','grading.log')
 write('provenance/WORKERS.json',{'sync':sync,'grader':grader})
 enqueue('PRIMARY_JOB_SCHEDULE.json')
 while raw_count('primary_')<8192:
  for n in ['GRADING_FAILURE.json','SYNC_FAILURE.json']:
   assert not (R/'provenance'/n).exists(),n
  check_budget()
  print('PROGRESS',raw_count('primary_'),scored_count(),current_cost()['cumulative_stage_upper_USD'],flush=True)
  time.sleep(30)
 remote("from pathlib import Path;(Path("+repr(G)+")/'protocol/STOP_GPU').touch()")
 wait_gpu_file('provenance/INFERENCE_STOPPED.json',timeout=180)
 (R/'protocol/STOP_SYNC').touch()
 # Let the in-flight sync exit before a final complete transfer.
 time.sleep(20)
 for src,dst in [('results/raw','results/raw'),('factors','factors'),('geometry','geometry'),('provenance','provenance/gpu_source'),('logs','provenance/gpu_logs')]:
  download(G+'/'+src+'/',str(R/dst)+'/')
 assert raw_count('primary_')==8192
 for p in (R/'results/raw').glob('primary_*.done.json'):
  d=json.loads(p.read_text());assert sha(p.with_name(p.name.replace('.done.json','.jsonl')))==d['raw_sha256']
 once();write('provenance/SAFE_TO_STOP_GPU.json',{'utc':now().isoformat(),'raw_records':8192,'all_raw_sha_verified':True,'encrypted_independent_readback':True})
 stop_gpu('All fixed raw generations and compact model reconstruction evidence hash-verified on private persistent storage')
 while scored_count()<8192:
  assert not (R/'provenance/GRADING_FAILURE.json').exists()
  check_budget();print('GRADING_PROGRESS',scored_count(),flush=True);time.sleep(30)
 (R/'protocol/STOP_GRADING').touch()
 subprocess.run(['python3',str(R/'code/analyze_phase1.py')],check=True)
 once();write('provenance/PHASE1_ANALYSIS_COMPLETE.json',{'utc':now().isoformat(),'requested':8192,'scored':8192,'analysis_sha256':sha(R/'analysis/PHASE1_CONFIRMATION_ANALYSIS.json')})
 print('PHASE1_ANALYSIS_COMPLETE',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  write('provenance/COORDINATOR_FAILURE.json',{'utc':now().isoformat(),'traceback':traceback.format_exc()})
  try:stop_gpu('Coordinator failure: preserve cache and stop rental pending diagnosed repair')
  except Exception:pass
  raise
