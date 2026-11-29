
from pathlib import Path
import json,base64,sys,os,hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
V=Path(__file__).resolve().parent
destination=Path(sys.argv[2]).resolve();assert destination.is_relative_to(Path('/root')),'Restore into protected local container /root storage, never the network mount.'
secret=Path(sys.argv[1]).read_bytes().strip();e=json.loads((V/'PRIVATE_RECOVERY_ENVELOPE.json').read_text())
kek=HKDF(algorithm=hashes.SHA256(),length=32,salt=base64.b64decode(e['salt_b64']),info=b'project2-phase1-private-recovery-envelope-v1').derive(secret)
key=AESGCM(kek).decrypt(base64.b64decode(e['nonce_b64']),base64.b64decode(e['wrapped_key_b64']),e['aad'].encode())
keypath=Path('/root/.p2_phase1_evidence_key');keypath.write_bytes(key);os.chmod(keypath,0o600)
destination.mkdir(parents=True,exist_ok=True);os.chmod(destination,0o700);count=0
for x in json.loads((V/'ENCRYPTED_MANIFEST.json').read_text())['files']:
 if not x.get('active',True):continue
 rel=Path(x['path']);assert not rel.is_absolute() and '..' not in rel.parts
 b=(V/'encrypted'/(str(rel)+'.aesgcm')).read_bytes();assert hashlib.sha256(b).hexdigest()==x['encrypted_sha256']
 data=AESGCM(key).decrypt(b[4:16],b[16:],str(rel).encode());assert hashlib.sha256(data).hexdigest()==x['plaintext_sha256']
 p=destination/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);count+=1
print('AUTHENTICATED_PRIVATE_EVIDENCE_RESTORED',count)
