
from ops import *
def run(q,code,timeout=60):
 a=['ssh','-i','/root/.ssh/p2cf1_transfer','-p',str(q['port']),'-o','StrictHostKeyChecking=accept-new','-o','UserKnownHostsFile=/root/.ssh/p2cf1_known_hosts','-o','ConnectTimeout=10','root@'+q['ip']]
 p=subprocess.run(a+['python3','-'],input=code,text=True,capture_output=True,timeout=timeout);assert p.returncode==0,p.stderr[-1000:];return p.stdout,a
def main():
 name='project2-failed-cache-archive-ca-20261029';rows=[p for p in api('/pods') if p.get('name')==name];assert len(rows)<=1
 body=json.loads((R/'provenance/PORTABLE_GPU_CREATION_REQUEST.json').read_text())['body']
 body.update(name=name,imageName='ubuntu:22.04',containerDiskInGb=10,gpuTypeIds=['NVIDIA A100 80GB PCIe','NVIDIA RTX PRO 6000 Blackwell Server Edition','NVIDIA H200'],networkVolumeId='kzun695rkx',dataCenterIds=['CA-MTL-3'])
 # Ubuntu needs Python only for file hashing; no scientific model is loaded.
 body['dockerStartCmd'][0]=body['dockerStartCmd'][0].replace('openssh-server rsync','openssh-server rsync python3')
 start=now().isoformat();write('provenance/FAILED_CACHE_ARCHIVE_REQUEST.json',{'utc':start,'body':body,'max_runtime_minutes':5,'purpose':'Retrieve unique failed-setup logs and receipts, not run model experiments'})
 p=rows[0] if rows else api('/pods',body,'POST')
 q={'id':p['id'],'created':start,'rate':p.get('costPerHr',5.29),'role':'FORENSIC_GPU','stop_after_hours':5/60,'networkVolumeId':'kzun695rkx'}
 write('provenance/FORENSIC_RESOURCE.json',q)
 cfg=json.loads((R/'protocol/GUARD_RESOURCES.json').read_text());cfg['resources']=[x for x in cfg['resources'] if x.get('role')!='FORENSIC_GPU']+[q];write('protocol/GUARD_RESOURCES.json',cfg)
 assert q['rate']<=5.29
 for i in range(24):
  try:
   p=api('/pods/'+q['id']);q.update(ip=p.get('publicIp'),port=(p.get('portMappings') or {}).get('22'));write('provenance/FORENSIC_RESOURCE.json',q);assert q['ip'] and q['port'];run(q,"print('READY')");break
  except Exception:time.sleep(5)
 else:raise RuntimeError('Archive-only pod startup timeout')
 code="from pathlib import Path\nimport hashlib,json\nR=Path("+repr(G)+")\nfolders=['code','data','geometry','logs','protocol','provenance','results/raw','jobs'];files=[]\nfor folder in folders:\n for p in sorted((R/folder).rglob('*')):\n  if not p.is_file() or p.is_symlink() or '__pycache__' in p.parts or p.name=='FORENSIC_COPY_MANIFEST.json':continue\n  h=hashlib.sha256(p.read_bytes()).hexdigest();files.append({'path':str(p.relative_to(R)),'sha256':h,'bytes':p.stat().st_size})\nz={'files':files,'primary_raw_files':len(list((R/'results/raw').glob('primary_*.jsonl'))),'primary_job_files':len(list((R/'jobs').glob('primary_*.json'))),'deduplicated_frozen_inputs_and_derived_models':'Already preserved and hash-verified in main private evidence; no newly trained weights on failed setup host.'}\n(R/'provenance/FORENSIC_COPY_MANIFEST.json').write_text(json.dumps(z,indent=2));print(json.dumps(z))"
 raw,args=run(q,code,timeout=90);manifest=json.loads(raw)
 dest=R/'provenance/failed_CA_setup';dest.mkdir(exist_ok=True)
 for folder in ['code','data','geometry','logs','protocol','provenance','results/raw','jobs']:
  target=dest/folder;target.mkdir(parents=True,exist_ok=True)
  p=subprocess.run(['rsync','-rt','--timeout=60','-e',' '.join(args[:-1]),args[-1]+':'+G+'/'+folder+'/',str(target)+'/'],capture_output=True,text=True,timeout=120);assert p.returncode==0,p.stderr
 for x in manifest['files']:assert sha(dest/x['path'])==x['sha256'],x['path']
 write('provenance/FAILED_CA_SETUP_ARCHIVE_VERIFIED.json',{'utc':now().isoformat(),'files_verified':len(manifest['files']),'primary_raw_files':manifest['primary_raw_files'],'primary_job_files':manifest['primary_job_files'],'unique_failed_setup_evidence_preserved':True,'large_frozen_model_inputs_deduplicated':True})
 once()
 api('/pods/'+q['id'],method='DELETE');write('provenance/FORENSIC_RESOURCE_STOPPED.json',{'utc':now().isoformat(),'id':q['id'],'deleted':True,'rate':q['rate'],'reason':'Failed setup evidence copied and independently hash-verified'})
 print('FAILED_CA_SETUP_EVIDENCE_RECOVERED_AND_ARCHIVE_GPU_DELETED',len(manifest['files']),manifest['primary_raw_files'],flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  write('provenance/FORENSIC_RECOVERY_FAILURE.json',{'utc':now().isoformat(),'traceback':traceback.format_exc()})
  p=R/'provenance/FORENSIC_RESOURCE.json'
  if p.exists():
   q=json.loads(p.read_text());api('/pods/'+q['id']+'/stop',method='POST');write('provenance/FORENSIC_RESOURCE_STOPPED.json',{'utc':now().isoformat(),'id':q['id'],'rate':q['rate'],'reason':'Archive-only retrieval failed; cache retained'})
  raise
