
from ops import *
from recover_failed_ca_setup import run
def main():
 original='msf0j3pxm6c5pq';state=api('/pods/'+original)
 if state.get('desiredStatus')=='RUNNING':
  write('provenance/ORIGINAL_CACHE_ALREADY_RUNNING.json',{'utc':now().isoformat(),'id':original,'lifecycle_not_changed':True});return
 start=now().isoformat()
 z=api('https://api.runpod.io/graphql',{'query':'mutation {podResume(input:{podId:"'+original+'",gpuCount:0,computeType:CPU,syncMachine:true}) {id desiredStatus gpuCount costPerHr}}'},'POST')
 write('provenance/ORIGINAL_CACHE_RECOVERY_RESPONSE_'+str(time.time_ns())+'.json',{'utc':start,'response':z})
 response=(z.get('data') or {}).get('podResume')
 if not response:
  print('ORIGINAL_CACHE_STILL_PROVIDER_BLOCKED',flush=True);return
 q={'id':original,'created':start,'rate':response.get('costPerHr',5.29),'role':'ORIGINAL_RECOVERY','stop_after_hours':5/60}
 write('provenance/ORIGINAL_RECOVERY_RESOURCE.json',q)
 cfg=json.loads((R/'protocol/GUARD_RESOURCES.json').read_text());cfg['resources']=[x for x in cfg['resources'] if x.get('role')!='ORIGINAL_RECOVERY']+[q];write('protocol/GUARD_RESOURCES.json',cfg)
 assert response['gpuCount']==0 and q['rate']<=5.29
 for i in range(20):
  try:
   p=api('/pods/'+original);q.update(ip=p.get('publicIp'),port=(p.get('portMappings') or {}).get('22'));write('provenance/ORIGINAL_RECOVERY_RESOURCE.json',q);assert q['ip'] and q['port'];run(q,"print('READY')");break
  except Exception:time.sleep(4)
 else:raise RuntimeError('Original recovery SSH unavailable')
 code="from pathlib import Path\nimport hashlib,json\nR=Path("+repr(G)+")\nfolders=['code','data','geometry','logs','protocol','provenance','results/raw','jobs'];files=[]\nfor folder in folders:\n for p in sorted((R/folder).rglob('*')):\n  if not p.is_file() or p.is_symlink() or '__pycache__' in p.parts or p.name=='ORIGINAL_COPY_MANIFEST.json':continue\n  files.append({'path':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size})\nz={'files':files,'primary_done_files':len(list((R/'results/raw').glob('primary_*.done.json'))),'partial_files':len(list((R/'results/raw').glob('primary_*.partial.jsonl'))),'deduplicated_frozen_weight_inputs':True}\n(R/'provenance/ORIGINAL_COPY_MANIFEST.json').write_text(json.dumps(z,indent=2));print(json.dumps(z))"
 raw,args=run(q,code,timeout=60);manifest=json.loads(raw);dest=R/'provenance/orphaned_attempt1';dest.mkdir(exist_ok=True)
 for folder in ['code','data','geometry','logs','protocol','provenance','results/raw','jobs']:
  target=dest/folder;target.mkdir(parents=True,exist_ok=True)
  p=subprocess.run(['rsync','-rt','--timeout=45','-e',' '.join(args[:-1]),args[-1]+':'+G+'/'+folder+'/',str(target)+'/'],capture_output=True,text=True,timeout=90);assert p.returncode==0,p.stderr
 for x in manifest['files']:assert sha(dest/x['path'])==x['sha256'],x['path']
 for done in (dest/'results/raw').glob('*.done.json'):
  d=json.loads(done.read_text());f=done.with_name(done.name.replace('.done.json','.jsonl'));assert sha(f)==d['raw_sha256']
 write('provenance/ORIGINAL_CACHE_RECOVERY_VERIFIED.json',{'utc':now().isoformat(),'files_verified':len(manifest['files']),'primary_done_files':manifest['primary_done_files'],'partial_files':manifest['partial_files'],'all_raw_receipt_hashes_match':True,'excluded_from_uniform_primary_cohort':True})
 once();api('/pods/'+original,method='DELETE');write('provenance/ORIGINAL_RECOVERY_STOPPED.json',{'utc':now().isoformat(),'id':original,'rate':q['rate'],'deleted_after_verified_recovery':True})
 print('ORIGINAL_CACHE_RECOVERED_HASH_VERIFIED_AND_POD_DELETED',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  write('provenance/ORIGINAL_RECOVERY_ERROR.json',{'utc':now().isoformat(),'traceback':traceback.format_exc()})
  p=R/'provenance/ORIGINAL_RECOVERY_RESOURCE.json'
  if p.exists():
   q=json.loads(p.read_text());api('/pods/'+q['id']+'/stop',method='POST');write('provenance/ORIGINAL_RECOVERY_STOPPED.json',{'utc':now().isoformat(),'id':q['id'],'rate':q['rate'],'cache_retained':True})
  raise
