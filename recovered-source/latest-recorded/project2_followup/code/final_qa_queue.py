import json,datetime,subprocess,sys,time
from pathlib import Path
R=Path('/workspace/project2_followup')
while not (R/'evidence/readiness_reports_complete.json').exists():time.sleep(10)
for name in ['final_quality.py','fresh_overlap.py','prefix_identifiability.py','polish_report.py']:
 print('FINAL_QA_START',name,flush=True)
 with (R/'logs'/('final_'+name+'.log')).open('w') as f:
  p=subprocess.run([sys.executable,'-u',str(R/'code'/name)],stdout=f,stderr=subprocess.STDOUT)
 assert p.returncode==0,(name,p.returncode)
(R/'evidence/final_qa_complete.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'programs':['final_quality','fresh_overlap','prefix_identifiability','polish_report'],'scope':'No activations or probes; token identity only; no selection changes.'},indent=2))
print('FINAL_QA_READY',flush=True)
