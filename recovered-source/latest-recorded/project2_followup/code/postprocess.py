import time,sys,subprocess,json,datetime
from pathlib import Path
R=Path('/workspace/project2_followup')
while not (R/'evidence/all_fresh_grading_complete.json').exists():time.sleep(10)
for name in ['invalid_infrastructure.py','cohorts.py','family_support.py','report_readiness.py','plot_readiness.py']:
 print('POSTPROCESS_START',name,datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
 with (R/'logs'/('post_'+name+'.log')).open('w') as f:
  p=subprocess.run([sys.executable,'-u',str(R/'code'/name)],stdout=f,stderr=subprocess.STDOUT)
 assert p.returncode==0,(name,p.returncode)
(R/'evidence/readiness_reports_complete.json').write_text(json.dumps({'completed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'programs':['invalid_infrastructure','cohorts','family_support','report_readiness','plot_readiness'],'scope':'Reports/manifest only; no extraction.'},indent=2))
print('ALL_READINESS_REPORTS_READY',flush=True)

