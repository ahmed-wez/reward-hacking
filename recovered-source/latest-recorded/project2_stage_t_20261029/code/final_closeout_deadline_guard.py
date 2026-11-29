from pathlib import Path
import time,json,requests,sys
deadline=float(sys.argv[1]);cpu='7d6qk51g5r2xly'
while time.time()<deadline:time.sleep(min(30,max(.1,deadline-time.time())))
key=Path('/root/.p2_stage_t_guard_key').read_text().strip()
r=requests.post('https://rest.runpod.io/v1/pods/'+cpu+'/stop',headers={'Authorization':'Bearer '+key,'User-Agent':'project2-stage-t-final-closeout-guard/1.0'},timeout=30)
p=Path('/workspace/project2_stage_t_20261029/FINAL_CLOSEOUT_DEADLINE_RECEIPT.json')
p.write_text(json.dumps({'stop_requested_CPU':cpu,'HTTP_status':r.status_code,'reason':'Fixed final-closeout deadline; retain private evidence and stopped root disk','deadline_epoch':deadline}))
