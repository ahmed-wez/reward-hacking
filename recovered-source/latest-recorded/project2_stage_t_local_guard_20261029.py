from pathlib import Path
import requests,json,time,datetime
C=Path('/private/tmp/project2_stage_t_operations_20261029.json')
S=Path('/private/tmp/project2_stage_t_local_guard_status_20261029.json')
headers={'Authorization':'Bearer '+Path('/Users/ahmedmohamed/Documents/ChatGPT/SPAR/.secrets/runpod_api_key').read_text().strip(),'User-Agent':'project2-stage-t-guard/1.0'}
while True:
    c=json.loads(C.read_text());now=datetime.datetime.now(datetime.timezone.utc);rows=[]
    for q in [c['CPU']]+c.get('GPUs',[]):
        try:
            r=requests.get('https://rest.runpod.io/v1/pods/'+q['id'],headers=headers,timeout=25)
            if r.status_code==404:rows.append({'id':q['id'],'deleted':True});continue
            r.raise_for_status();p=r.json()
            created=q.get('created_iso',c['stage_start_utc']);hours=(now-datetime.datetime.fromisoformat(created)).total_seconds()/3600
            row={'id':q['id'],'status':p.get('desiredStatus'),'hours':hours}
            if p.get('desiredStatus')=='RUNNING' and hours>=q['stop_after_hours']:
                z=requests.post('https://rest.runpod.io/v1/pods/'+q['id']+'/stop',headers=headers,timeout=25);z.raise_for_status();row['action']='STOP_RUNTIME_CAP'
            rows.append(row)
        except Exception as e:rows.append({'id':q['id'],'error_type':type(e).__name__})
    S.write_text(json.dumps({'utc':now.isoformat(),'rows':rows},indent=2))
    if rows and all(x.get('deleted') for x in rows):break
    time.sleep(45)
