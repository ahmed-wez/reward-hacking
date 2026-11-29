
"""Offload completed-arm intermediate checkpoints; preserve private durable copies."""
from pathlib import Path
import json,time,hashlib,subprocess,datetime,traceback,os
os.nice(10)
R=Path('/workspace/project2_durability_v1_20261026')
SSH=['ssh','-i','/root/.ssh/p2_durability_transfer','-p','15789','-o','StrictHostKeyChecking=accept-new','-o','UserKnownHostsFile=/root/.ssh/p2_durability_known_hosts','-o','ConnectTimeout=15','root@212.247.220.137','python3','-']
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
while not (R/'protocol/STOP_EVIDENCE_SYNC').exists():
 try:
  protocol=json.loads((R/'protocol/PRIMARY_FREEZE.json').read_text());final=protocol['updates']
  for c in sorted((R/'results/completed').glob('*.json')):
   seed,arm=c.stem.split('_');seed=int(seed)
   if seed not in protocol['run_seeds'] or arm not in protocol['arms']:continue
   receipt=R/'provenance/checkpoint_offload'/c.name
   if receipt.exists():continue
   folder=R/f'checkpoints/{seed}/{arm}';todo=[]
   for p in sorted(folder.glob('step*.json')):
    step=int(p.stem.removeprefix('step'))
    if step==final:continue
    v=json.loads(p.read_text());weights=p.with_suffix('.safetensors')
    assert weights.exists() and sha(weights)==v['trainable_bf16_sha256'],str(weights)
    todo.append({'path':str(weights.relative_to(R)),'sha256':v['trainable_bf16_sha256'],'step':step})
   assert len(todo)==len(protocol['evaluation_steps'])-2
   script="from pathlib import Path\nimport hashlib,json,os\nos.nice(10)\nR=Path("+repr(str(R))+")\nitems=json.loads("+repr(json.dumps(todo))+")\nassert (R/"+repr(str(c.relative_to(R)))+").exists()\nfor x in items:\n p=R/x['path']\n if not p.exists():continue\n h=hashlib.sha256()\n with p.open('rb') as f:\n  for b in iter(lambda:f.read(8388608),b''):h.update(b)\n assert h.hexdigest()==x['sha256'],str(p)\n p.unlink()\nprint('VERIFIED_DUPLICATE_INTERMEDIATE_GPU_COPIES_OFFLOADED')"
   q=subprocess.run(SSH,input=script,text=True,capture_output=True,timeout=300);assert q.returncode==0,q.stderr
   receipt.parent.mkdir(parents=True,exist_ok=True)
   temp=receipt.with_suffix('.incoming');temp.write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seed':seed,'arm':arm,'CPU_private_volume_hash_readback_verified':True,'GPU_file_hash_checked_before_duplicate_unlink':True,'private_volume':'sflbleohh6','files':todo,'final_step_and_masters_retained_on_GPU':True},indent=2));temp.replace(receipt)
 except Exception:print(datetime.datetime.now(datetime.timezone.utc).isoformat(),traceback.format_exc(),flush=True)
 time.sleep(30)
