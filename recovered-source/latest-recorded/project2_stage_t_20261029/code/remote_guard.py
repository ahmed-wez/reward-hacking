from pathlib import Path
import requests,json,time,datetime
R=Path('/root/project2_stage_t_20261029')
h={'Authorization':'Bearer '+Path('/root/.p2_stage_t_guard_key').read_text().strip(),'User-Agent':'project2-stage-t-guard/1.0'}
while not (R/'protocol/STOP_REMOTE_GUARD').exists():
 c=json.loads((R/'protocol/RESOURCE_REGISTRY.json').read_text());now=datetime.datetime.now(datetime.timezone.utc);rows=[]
 try:
  v=requests.post('https://api.runpod.io/graphql',headers=h,json={'query':'query {myself {clientBalance}}'},timeout=25);v.raise_for_status();balance=v.json()['data']['myself']['clientBalance']
 except Exception:balance=None
 for q in c['resources']:
  try:
   z=requests.get('https://rest.runpod.io/v1/pods/'+q['id'],headers=h,timeout=25)
   if z.status_code==404:rows.append({'id':q['id'],'deleted':True});continue
   z.raise_for_status();p=z.json();hours=(now-datetime.datetime.fromisoformat(q['created_iso'])).total_seconds()/3600
   row={'id':q['id'],'status':p.get('desiredStatus'),'elapsed_hours':hours}
   reasons=[]
   if hours>=q['max_hours']:reasons.append('RUNTIME_LIMIT')
   if q['role']=='GPU' and balance is not None and balance<15:reasons.append('SHARED_PREPAID_RESERVE')
   if reasons and p.get('desiredStatus')=='RUNNING':
    z=requests.post('https://rest.runpod.io/v1/pods/'+q['id']+'/stop',headers=h,timeout=25);z.raise_for_status();row.update(action='STOP_PRESERVING_STORAGE',reasons=reasons)
    (R/'provenance'/('GUARD_STOP_'+q['id']+'_'+str(time.time_ns())+'.json')).write_text(json.dumps(row,indent=2))
   rows.append(row)
  except Exception as e:rows.append({'id':q['id'],'error_type':type(e).__name__})
 (R/'provenance/GUARD_STATUS.json').write_text(json.dumps({'utc':now.isoformat(),'shared_balance':balance,'rows':rows},indent=2))
 time.sleep(45)
