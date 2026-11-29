
from pathlib import Path
import json,os,hashlib,datetime,time,fcntl
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
R=Path('/root/project2_confirmation_v1_20261029');V=Path('/workspace/project2_confirmation_v1_20261029');KEY=Path('/root/.p2_phase1_evidence_key');LOCK=Path('/root/.p2cf1_persistence.lock')
def sha(b):return hashlib.sha256(b).hexdigest()
def load_index():
 p=V/'ENCRYPTED_MANIFEST.json'
 return {x['path']:x for x in json.loads(p.read_text())['files']} if p.exists() else {}
def write_index(entries):
 rec={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'format':'P2E1 +12-byte nonce + AES256-GCM ciphertext/tag; relative-path AAD','files':sorted(entries.values(),key=lambda x:x['path']),'key_excluded_from_evidence':True,'root_private_working_directory':str(R),'no_scientific_data_exported_to_physical_computer':True}
 p=V/'ENCRYPTED_MANIFEST.json';tmp=p.with_suffix('.incoming')
 with tmp.open('w') as f:json.dump(rec,f,indent=2);f.flush();os.fsync(f.fileno())
 tmp.replace(p);return rec
def encrypted_entry(p,previous,aes):
 rel=str(p.relative_to(R));st=p.stat();dest=V/'encrypted'/(rel+'.aesgcm')
 if previous and previous['source_mtime_ns']==st.st_mtime_ns and previous['plaintext_bytes']==st.st_size and dest.exists():return previous
 data=p.read_bytes();after=p.stat()
 if (st.st_size,st.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):return previous
 nonce=os.urandom(12);sealed=b'P2E1'+nonce+aes.encrypt(nonce,data,rel.encode());dest.parent.mkdir(parents=True,exist_ok=True);tmp=dest.with_name(dest.name+'.incoming')
 with tmp.open('wb') as f:f.write(sealed);f.flush();os.fsync(f.fileno())
 tmp.replace(dest);back=dest.read_bytes();assert back[:4]==b'P2E1' and sha(aes.decrypt(back[4:16],back[16:],rel.encode()))==sha(data)
 return {'path':rel,'plaintext_bytes':len(data),'plaintext_sha256':sha(data),'encrypted_bytes':len(sealed),'encrypted_sha256':sha(sealed),'source_mtime_ns':st.st_mtime_ns}
def persist_file(p):
 p=Path(p);assert p.is_relative_to(R) and p.is_file()
 with LOCK.open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);entries=load_index();rel=str(p.relative_to(R));entry=encrypted_entry(p,entries.get(rel),AESGCM(KEY.read_bytes()))
  if entry:
   entry['active']=True;entries[rel]=entry
  return write_index(entries)
def once():
 with LOCK.open('a') as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);entries=load_index();aes=AESGCM(KEY.read_bytes())
  for p in sorted(R.rglob('*')):
   if not p.is_file() or p.is_symlink() or '__pycache__' in p.parts or p.name.endswith('.incoming'):continue
   rel=str(p.relative_to(R));entry=encrypted_entry(p,entries.get(rel),aes)
   if entry:
    entry['active']=True;entries[rel]=entry
  for rel,entry in entries.items():
   if not (R/rel).is_file():entry['active']=False
  return write_index(entries)
if __name__=='__main__':
 while True:
  d=once();print('ENCRYPTED_PERSISTENCE_VERIFIED',d['utc'],len(d['files']),flush=True)
  if (R/'protocol/STOP_ENCRYPTED_PERSISTENCE').exists():break
  time.sleep(45)
