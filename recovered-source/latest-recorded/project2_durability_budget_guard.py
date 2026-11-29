from pathlib import Path
import urllib.request,urllib.error,json,ssl,certifi,datetime,time,subprocess,sys
p2ctx=ssl.create_default_context(cafile=certifi.where())
p2key=Path('/Users/ahmedmohamed/Documents/ChatGPT/SPAR/.secrets/runpod_api_key').read_text().strip()
def api(path,body=None,method=None):
    url=path if path.startswith('https://') else 'https://rest.runpod.io/v1'+path
    req=urllib.request.Request(url,data=json.dumps(body).encode() if body is not None else None,headers={'Authorization':'Bearer '+p2key,'User-Agent':'project2-durability/1.0','Content-Type':'application/json'},method=method)
    try:
        with urllib.request.urlopen(req,context=p2ctx,timeout=40) as r:
            raw=r.read()
            return json.loads(raw) if raw else None
    except urllib.error.HTTPError as e:
        if e.code==404 and (method is None or method=='GET'):return {'API404':True}
        raise RuntimeError('HTTP '+str(e.code)+': '+e.read().decode().replace(p2key,'[REDACTED]')[:500])

configuration=Path('/private/tmp/project2_durability_guard_resources.json')
out=Path('/private/tmp/project2_durability_guard_status.json')
while True:
    now=datetime.datetime.now(datetime.timezone.utc);rows=[];active=False
    resources=json.loads(configuration.read_text())['resources']
    resources=json.loads(configuration.read_text())['resources']
    for q in resources:
        try:
            p=api('/pods/'+q['id'])
            hours=(now-datetime.datetime.fromisoformat(q['created'])).total_seconds()/3600
            if not p.get('API404') and p.get('desiredStatus')=='RUNNING':
                active=True
                if hours>=q['stop_after_hours']:
                    api('/pods/'+q['id']+'/stop',method='POST')
                    rows.append({'id':q['id'],'action':'STOP_WITH_STORAGE_PRESERVED','hours':hours})
                else:rows.append({'id':q['id'],'running':True,'elapsed_hours':hours,'rate_upper':q['rate']})
            else:rows.append({'id':q['id'],'not_running':True})
        except Exception as e:rows.append({'id':q['id'],'error':type(e).__name__+': '+str(e)[:200]})
    out.write_text(json.dumps({'utc':now.isoformat(),'rows':rows,'guard':'Stops only explicitly named Project-2 resources. Does not delete unique evidence.'},indent=2))
    if not active and all(x.get('not_running') for x in rows):break
    time.sleep(60)
