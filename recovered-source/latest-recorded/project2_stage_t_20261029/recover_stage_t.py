from pathlib import Path
import sys,json,hashlib,os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
V=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
 if len(sys.argv)!=3:raise SystemExit('Usage: python3 recover_stage_t.py /root/raw_phase1_key /root/project2_stage_t_20261029')
 keypath=Path(sys.argv[1]);dest=Path(sys.argv[2])
 assert keypath.is_relative_to('/root') and dest.is_relative_to('/root')
 receipt=json.loads((V/'PAUSE_CHECKPOINT_RECEIPT.json').read_text());mp=V/'ENCRYPTED_MANIFEST.json';assert sha(mp.read_bytes())==receipt['manifest_sha256']
 raw=keypath.read_bytes();assert len(raw)==32;key=HKDF(algorithm=hashes.SHA256(),length=32,salt=None,info=b'project2-stage-t-persistence-v1').derive(raw);aes=AESGCM(key)
 dest.mkdir(mode=0o700,parents=True,exist_ok=True);n=0
 for x in json.loads(mp.read_text())['files']:
  if not x.get('active',True):continue
  rel=Path(x['path']);assert not rel.is_absolute() and '..' not in rel.parts
  sealed=(V/'encrypted'/(str(rel)+'.aesgcm')).read_bytes();assert sha(sealed)==x['encrypted_sha256'];assert sealed[:4]==b'P2E1'
  data=aes.decrypt(sealed[4:16],sealed[16:],str(rel).encode());assert sha(data)==x['plaintext_sha256'];p=dest/rel;p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix(p.suffix+'.recovery');tmp.write_bytes(data);tmp.chmod(0o600);tmp.replace(p);n+=1
 k=Path('/root/.p2_stage_t_persistence_key');k.write_bytes(key);k.chmod(0o600)
 old=Path('/root/.p2_stage_t_evidence_key')
 if not old.exists():old.write_bytes(raw);old.chmod(0o600)
 print('STAGE_T_FILES_RECOVERED_AND_HASH_VERIFIED',n)
if __name__=='__main__':main()
