from pathlib import Path
import json,sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
V=Path(__file__).parent;key=Path(sys.argv[1]).read_bytes();D=Path(sys.argv[2]);D.mkdir(parents=True,exist_ok=True)
for x in json.loads((V/'ENCRYPTED_MANIFEST.json').read_text())['files']:
 rel=x['path'];b=(V/'encrypted'/(rel+'.aesgcm')).read_bytes();data=AESGCM(key).decrypt(b[4:16],b[16:],rel.encode());p=D/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
print('PRIVATE_EVIDENCE_RESTORED')
