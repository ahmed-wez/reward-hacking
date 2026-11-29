
from pathlib import Path
import json,time,sys,hashlib,datetime,traceback,subprocess
R=Path('/root/project2_confirmation_v1_20261029');sys.path.insert(0,str(R/'code'))
import ops
from private_persistence import persist_file,once
def main():
 while not (R/'protocol/STOP_SYNC').exists():
  start=time.time()
  for src,dst in [('results/raw','results/raw'),('factors','factors'),('geometry','geometry'),('provenance','provenance/gpu_source'),('logs','provenance/gpu_logs')]:
   (R/dst).mkdir(parents=True,exist_ok=True);ops.download(ops.G+'/'+src+'/',str(R/dst)+'/')
  if not (R/'data/TOKEN_IDS.json').exists():
   try:ops.download(ops.G+'/data/TOKEN_IDS.json',R/'data/TOKEN_IDS.json')
   except Exception:pass
  for done in (R/'results/raw').glob('*.done.json'):
   d=json.loads(done.read_text());raw=done.with_name(done.name.replace('.done.json','.jsonl'))
   if raw.exists():assert ops.sha(raw)==d['raw_sha256'],raw.name
  once();print('PRIVATE_SYNC_AND_ENCRYPTED_PERSISTENCE',datetime.datetime.now(datetime.timezone.utc).isoformat(),round(time.time()-start,2),flush=True);time.sleep(10)
if __name__=='__main__':
 try:main()
 except Exception:
  p=R/'provenance/SYNC_FAILURE.json';p.write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'traceback':traceback.format_exc()},indent=2));persist_file(p);raise
