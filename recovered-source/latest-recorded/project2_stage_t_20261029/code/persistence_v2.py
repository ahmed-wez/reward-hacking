from pathlib import Path
import os,json,hashlib,time,datetime,fcntl
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
R=Path('/root/project2_stage_t_20261029');V=Path('/workspace/project2_stage_t_20261029')
KEY=Path('/root/.p2_stage_t_persistence_key');M=Path('/root/.p2_stage_t_persistence_index_v2');L=Path('/root/.p2_stage_t_persistence_locks_v2')
M.mkdir(mode=0o700,exist_ok=True);L.mkdir(mode=0o700,exist_ok=True)
def digest(b):return hashlib.sha256(b).hexdigest()
def atomic(p,b):
 p.parent.mkdir(parents=True,exist_ok=True);q=p.with_name(p.name+'.'+str(os.getpid())+'.incoming')
 with q.open('wb') as f:f.write(b);f.flush();os.fsync(f.fileno())
 q.replace(p)
def keyname(rel):return digest(rel.encode())+'.json'
def persist_file(p):
 p=Path(p);assert p.is_relative_to(R) and p.is_file() and not p.is_symlink()
 rel=p.relative_to(R).as_posix();name=keyname(rel);local=M/name
 with (L/name).open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);old=json.loads(local.read_text()) if local.exists() else None;st=p.stat()
  dest=V/'encrypted'/(rel+'.aesgcm')
  if old and old.get('active',True) and old['source_mtime_ns']==st.st_mtime_ns and old['plaintext_bytes']==st.st_size and dest.exists():return old
  data=p.read_bytes();after=p.stat()
  if (st.st_size,st.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):return old
  aes=AESGCM(KEY.read_bytes());nonce=os.urandom(12);sealed=b'P2E1'+nonce+aes.encrypt(nonce,data,rel.encode());atomic(dest,sealed)
  back=dest.read_bytes();assert back[:4]==b'P2E1' and digest(aes.decrypt(back[4:16],back[16:],rel.encode()))==digest(data)
  entry={'path':rel,'plaintext_bytes':len(data),'plaintext_sha256':digest(data),'encrypted_bytes':len(sealed),'encrypted_sha256':digest(sealed),'source_mtime_ns':st.st_mtime_ns,'active':True,'verified_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
  b=json.dumps(entry,sort_keys=True).encode();atomic(V/'metadata'/name,b);assert (V/'metadata'/name).read_bytes()==b;atomic(local,b);return entry
def seed_legacy():
 p=V/'ENCRYPTED_MANIFEST.json'
 if p.exists():
  for x in json.loads(p.read_text()).get('files',[]):
   q=M/keyname(x['path'])
   if not q.exists():atomic(q,json.dumps(x,sort_keys=True).encode())
def once():
 seed_legacy();entries=[]
 for p in sorted(R.rglob('*')):
  if not p.is_file() or p.is_symlink() or '__pycache__' in p.parts or p.name.endswith('.incoming'):continue
  z=persist_file(p)
  if z:entries.append(z)
 active={x['path'] for x in entries}
 for p in M.glob('*.json'):
  z=json.loads(p.read_text())
  if z['path'] not in active and not (R/z['path']).exists():
   z['active']=False;b=json.dumps(z,sort_keys=True).encode();atomic(p,b);atomic(V/'metadata'/p.name,b);entries.append(z)
 rec={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'version':'per-file-journal-v2','format':'P2E1+12nonce+AES256GCM ciphertext/tag; relative-path AAD','files':sorted(entries,key=lambda x:x['path']),'key_excluded_from_evidence':True,'root_private_working_directory':str(R),'scientific_data_exported_to_physical_computer':False,'recovery':'Merge latest per-file metadata records over this periodic manifest; skip inactive records and restore under root only.'}
 atomic(V/'ENCRYPTED_MANIFEST.json',json.dumps(rec,indent=2).encode());return rec
if __name__=='__main__':
 while True:
  x=once();print('PERSISTENCE_V2_READBACK_VERIFIED',x['utc'],len(x['files']),flush=True)
  if (R/'protocol/STOP_PERSISTENCE_V2').exists():break
  time.sleep(45)
