from pathlib import Path
import sys,json,time,traceback
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
from persistence_v2 import once,atomic
CPU='7d6qk51g5r2xly'
while True:
 try:
  if (R/'provenance'/('RESOURCE_STOPPED_'+CPU+'.json')).exists():break
  a=api('https://api.runpod.io/graphql',{'query':'query {myself {clientBalance}}'},'POST')['data']['myself']
  if float(a['clientBalance'])<5:
   q={'utc':now().isoformat(),'reason':'Shared prepaid below5USD; preserve incomplete fixed experiment before provider-wide depletion','balance_USD':a['clientBalance'],'only_project_owned_CPU_stopped':CPU,'scientific_results_not_reclassified':True,'resume_fixed_cached_rows_without_extra_draws':True}
   write('provenance/LOW_RUNWAY_CPU_PAUSE_CHECKPOINT.json',q)
   (R/'protocol/STOP_T2_GRADING').touch()
   time.sleep(8)
   m=once();atomic(V/'LOW_RUNWAY_CPU_PAUSE_RECEIPT.json',json.dumps({'utc':now().isoformat(),'files':len(m['files']),'manifest_sha256':sha(V/'ENCRYPTED_MANIFEST.json'),'scientific_data_private_only':True},indent=2).encode())
   write('provenance/RESOURCE_STOPPED_'+CPU+'.json',dict(q,timestamp_semantics='CPU stop requested after encrypted checkpoint; verify provider state on resume'))
   once();api('/pods/'+CPU+'/stop',method='POST');break
 except Exception as e:
  write('provenance/CPU_RUNWAY_GUARD_TRANSIENT_'+str(time.time_ns())+'.json',{'utc':now().isoformat(),'error_type':type(e).__name__})
 time.sleep(60)
