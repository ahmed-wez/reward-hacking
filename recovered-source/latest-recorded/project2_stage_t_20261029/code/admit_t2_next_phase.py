from pathlib import Path
import sys,json
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
from stage_t_resource_v2 import profile,financial,estimate
def admit(filename):
 p=R/'protocol'/filename;choice=json.loads(p.read_text())
 assert choice['scientific_protocol_sha256']==sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json')
 scheduled={x['job']:x for pp in (R/'data').glob('T2_SCHEDULE_*.json') for x in json.loads(pp.read_text())}
 jobs=[scheduled[k] for k in choice['allowed_jobs']]
 pp=profile();write('provenance/T2_COMPLETE_DEVELOPMENT_TIMING_PROFILE_V2.json',pp)
 f=financial(jobs,pp);write('provenance/FINANCIAL_ADMISSION_'+p.stem+'.json',f)
 if not all(f[x] for x in ['stage_cap_pass','global22_GPU_hour_cap_pass','prepaid_runway_pass']):
  print('NOT_ADMITTED',json.dumps(f,indent=2));return False
 assert not any((R/'results/raw'/(j['job']+'.done.json')).exists() for j in jobs)
 write('provenance/choice_before_resource_fields/'+p.name,choice)
 choice.update(max_GPU_hours=f['phase']['hard_max_GPU_hours'],resource_admission_utc=now().isoformat(),financial_admission_sha256=sha(R/'provenance'/('FINANCIAL_ADMISSION_'+p.stem+'.json')))
 write('protocol/'+p.name,choice);print('RESOURCE_ADMITTED',json.dumps(f,indent=2));return True
if __name__=='__main__':sys.exit(0 if admit(sys.argv[1]) else 2)
