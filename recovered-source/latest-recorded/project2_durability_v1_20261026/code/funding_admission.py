
from pathlib import Path
import urllib.request,ssl,json,time,datetime,hashlib,subprocess,traceback
try:
 import certifi
 ctx=ssl.create_default_context(cafile=certifi.where())
except ImportError:ctx=ssl.create_default_context()
R=Path('/workspace/project2_durability_v1_20261026')
key=Path('/root/.p2_durability_guard_key').read_text().strip()
def atomic(p,v):
 q=p.with_suffix('.incoming');q.write_text(json.dumps(v,indent=2));q.replace(p)
ssh='ssh -i /root/.ssh/p2_durability_transfer -p 12301 -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/root/.ssh/p2_durability_known_hosts -o ConnectTimeout=15'
while not (R/'provenance/RUNWAY_ADMISSION.json').exists():
 try:
  req=urllib.request.Request('https://api.runpod.io/graphql',data=json.dumps({'query':'query { myself { clientBalance currentSpendPerHr } }'}).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'},method='POST')
  with urllib.request.urlopen(req,context=ctx,timeout=30) as h:account=json.load(h)['data']['myself']
  stamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
  with (R/'provenance/RUNWAY_BALANCE_CHECKS.jsonl').open('a') as f:f.write(json.dumps({'utc':stamp,**account})+'\n')
  if account['clientBalance']>=290:
   protocol=R/'protocol/PRIMARY_FREEZE.json'
   receipt={'utc':stamp,'passed':True,'protocol_sha256':hashlib.sha256(protocol.read_bytes()).hexdigest(),'actual_shared_prepaid_USD':account['clientBalance'],'actual_shared_spend_per_hour':account['currentSpendPerHr'],'required_minimum_at_admission_USD':290,'stage_ceiling_USD':300,'maximum_project_stage_commitment_USD':293.51,'H200_runtime_cap_hours':24.5,'CPU_runtime_cap_hours':32,'shared_prepaid_stop_reserve_USD':15,'reason':'Verified actual prepaid runway after requested credit; no inference from promise or elapsed time. Behavioral baseline gate remains independently mandatory.'}
   p=R/'provenance/RUNWAY_ADMISSION.json';atomic(p,receipt)
   cfg=json.loads((R/'protocol/GUARD_RESOURCES.json').read_text())
   for q in cfg['resources']:q['stop_after_hours']=24.5 if q['id']=='4zipxdkn1zr903' else 32
   cfg['purpose']='Verified funded frozen primary protocol, hard stage commitment293.51USD maximum; prepaid reserve15USD; only Project-2 resources.'
   atomic(R/'protocol/GUARD_RESOURCES.json',cfg)
   for p in [p,R/'protocol/GUARD_RESOURCES.json']:
    subprocess.run(['rsync','-rt','--timeout=90','-e',ssh,str(p),'root@212.247.220.137:'+str(p.parent)+'/'],check=True,capture_output=True,timeout=120)
   print('RUNWAY_ADMITTED',json.dumps(receipt),flush=True);break
 except Exception:print(traceback.format_exc(),flush=True)
 time.sleep(45)
