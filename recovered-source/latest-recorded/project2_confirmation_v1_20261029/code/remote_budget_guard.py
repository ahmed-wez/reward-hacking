
from pathlib import Path
import urllib.request,urllib.error,ssl,json,time,datetime
try:
 import certifi
 ctx=ssl.create_default_context(cafile=certifi.where())
except ImportError:ctx=ssl.create_default_context()
key=Path('/root/.p2_durability_guard_key').read_text().strip()
R=Path('/workspace/project2_confirmation_v1_20261029')
def request(path,method='GET',body=None):
 url=path if path.startswith('https://') else 'https://rest.runpod.io/v1'+path
 req=urllib.request.Request(url,data=json.dumps(body).encode() if body is not None else None,method=method,headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','User-Agent':'project2-durability-budget-guard/3.0'})
 try:
  with urllib.request.urlopen(req,context=ctx,timeout=25) as h:
   data=h.read();return json.loads(data) if data else {}
 except urllib.error.HTTPError as e:
  if e.code==404:return {'API404':True}
  raise RuntimeError('HTTP '+str(e.code))
def write(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix('.incoming');tmp.write_text(json.dumps(x,indent=2));tmp.replace(p)
while not (R/'protocol/STOP_CLOUD_GUARD').exists():
 now=datetime.datetime.now(datetime.timezone.utc);rows=[];active=False
 cfg=json.loads((R/'protocol/GUARD_RESOURCES.json').read_text());balance=None;balance_error=None
 try:balance=request('https://api.runpod.io/graphql','POST',{'query':'query { myself { clientBalance currentSpendPerHr } }'})['data']['myself']['clientBalance']
 except Exception as e:balance_error=str(e)[:100]
 for q in cfg['resources']:
  try:
   pod=request('/pods/'+q['id']);hours=(now-datetime.datetime.fromisoformat(q['created'])).total_seconds()/3600
   row={'id':q['id'],'elapsed_hours':hours,'running':pod.get('desiredStatus')=='RUNNING'}
   if row['running']:
    active=True
    reasons=[]
    if hours>=q['stop_after_hours']:reasons.append('PROSPECTIVE_RUNTIME_CAP')
    if q.get('role')=='GPU':
     if balance is not None and balance<cfg.get('minimum_shared_prepaid_USD',15):reasons.append('PREPAID_RESERVE')
     if (R/'provenance/SAFE_TO_STOP_GPU.json').exists():reasons.append('HASH_VERIFIED_GPU_EVIDENCE_DURABLE')
    if reasons:
     row.update(action='STOP_PRESERVING_STORAGE',reasons=reasons)
     write(R/f'provenance/CLOUD_GUARD_STOP_{q["id"]}_{int(time.time())}.json',{'utc':now.isoformat(),'resource':row,'shared_balance':balance})
     request('/pods/'+q['id']+'/stop','POST')
   rows.append(row)
  except Exception as e:rows.append({'id':q['id'],'error':str(e)[:100]})
 write(R/'provenance/CLOUD_BUDGET_GUARD_STATUS.json',{'utc':now.isoformat(),'rows':rows,'shared_balance_USD':balance,'balance_error':balance_error,'key_file_root_only_not_in_evidence':True})
 if not active:break
 time.sleep(45)
