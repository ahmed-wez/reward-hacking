import pathlib,subprocess,json,time,datetime
R=pathlib.Path('/workspace/project2_mechanism_evolution_v1_20261026')
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
while not ((R/'evidence/L_STAGE_STATUS.json').exists() and (R/'evidence/GPU_DELETION_RECEIPT.json').exists()):
 if (R/'evidence/STOP_REQUESTED').exists():raise RuntimeError('Stopped before poststage analyses')
 time.sleep(15)
scripts=['audit_final_data.py','audit_evaluator_concordance_final.py','cohort_uncertainty_sensitivity.py','describe_L_contrasts.py','describe_L_within_condition_prediction.py','audit_L_actual_patch_numerics.py','audit_L_portable_readout.py','create_final_figures.py']
results=[]
for n in scripts:
 print(now(),'START',n,flush=True)
 p=subprocess.run(['python3',str(R/'code'/n)],capture_output=True,text=True)
 result={'script':n,'exitcode':p.returncode,'stdout':p.stdout,'stderr':p.stderr,'utc':now()};results.append(result)
 print(json.dumps(result),flush=True)
 if p.returncode:
  (R/'evidence/POSTSTAGE_ANALYSIS_FAILURE.json').write_text(json.dumps({'utc':now(),'results':results},indent=2));raise RuntimeError('Poststage diagnostic failed: '+n)
(R/'evidence/POSTSTAGE_ANALYSES_COMPLETE.json').write_text(json.dumps({'utc':now(),'all_successful':True,'results':results},indent=2))
print('POSTSTAGE_ANALYSES_COMPLETE',flush=True)
