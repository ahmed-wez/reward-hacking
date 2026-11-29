from pathlib import Path
import urllib.request,urllib.error,json,ssl,certifi,datetime,time,subprocess,sys
ctx=ssl.create_default_context(cafile=certifi.where())
p2key=Path('/Users/ahmedmohamed/Documents/ChatGPT/SPAR/.secrets/runpod_api_key').read_text().strip()
def api(path,body=None,method=None):
 url=path if path.startswith('https://') else 'https://rest.runpod.io/v1'+path
 req=urllib.request.Request(url,data=json.dumps(body).encode() if body is not None else None,headers={'Authorization':'Bearer '+p2key,'Content-Type':'application/json','User-Agent':'project2-resume/1.0'},method=method)
 try:
  with urllib.request.urlopen(req,context=ctx,timeout=40) as r:
   b=r.read();return json.loads(b) if b else {}
 except urllib.error.HTTPError as e:
  if e.code==404:return {'API404':True}
  raise RuntimeError('HTTP '+str(e.code)+' '+e.read().decode().replace(p2key,'[REDACTED]')[:300])

configuration=Path('/private/tmp/project2_resume_guard_20261028.json')
while True:
 cfg=json.loads(configuration.read_text());rows=[];active=False;stamp=datetime.datetime.now(datetime.timezone.utc)
 try:balance=api('https://api.runpod.io/graphql',{'query':'query { myself { clientBalance } }'},'POST')['data']['myself']['clientBalance']
 except Exception:balance=None
 for q in cfg['resources']:
  try:
   p=api('/pods/'+q['id']);h=(stamp-datetime.datetime.fromisoformat(q['created'])).total_seconds()/3600
   if p.get('desiredStatus')=='RUNNING':
    active=True
    if h>=q['stop_after_hours'] or (q['role']=='GPU' and balance is not None and balance<15):
     api('/pods/'+q['id']+'/stop',method='POST');rows.append({'id':q['id'],'action':'STOP_PRESERVING_STORAGE','hours':h})
    else:rows.append({'id':q['id'],'running':True,'hours':h})
   else:rows.append({'id':q['id'],'not_running':True})
  except Exception as e:rows.append({'id':q['id'],'error':str(e)[:120]})
 Path('/private/tmp/project2_resume_guard_status_20261028.json').write_text(json.dumps({'utc':stamp.isoformat(),'rows':rows,'balance':balance},indent=2))
 if not active and all(r.get('not_running') for r in rows):break
 time.sleep(45)
