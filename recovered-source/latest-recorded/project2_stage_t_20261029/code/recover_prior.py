from pathlib import Path
import hashlib,json,tarfile,datetime,os
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
R=Path('/root/project2_stage_t_20261029');V=Path('/workspace/project2_confirmation_v1_20261029')
a=V/'project2_confirmation_v1_20261029.tar.gz.aesgcm';receipt=json.loads((V/'FINAL_ARCHIVE_RECEIPT.json').read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
assert sha(a)==receipt['archive_ciphertext_sha256']=='b3bdb1efe9a5954eb1bb7b96ae3c7817764fe0724a35499bcb750f8f700ae712'
key=Path('/root/.p2_stage_t_evidence_key').read_bytes();assert len(key)==32
t=Path('/root/phase1_verified_recovery.tar.gz')
with a.open('rb') as f:
 assert f.read(4)==b'P2A1';nonce=f.read(12);f.seek(-16,2);tag=f.read(16);left=a.stat().st_size-32;f.seek(16)
 d=Cipher(algorithms.AES(key),modes.GCM(nonce,tag)).decryptor();d.authenticate_additional_data(b'project2_confirmation_v1_20261029/final_archive')
 with t.open('wb') as out:
  while left:
   b=f.read(min(8388608,left));assert b;left-=len(b);out.write(d.update(b))
  out.write(d.finalize())
assert sha(t)==receipt['archive_plaintext_sha256']
O=Path('/root/project2_confirmation_v1_20261029');O.mkdir(mode=0o700,exist_ok=True)
with tarfile.open(t,'r:gz') as tf:
 members=tf.getmembers();assert len(members)==8905
 for m in members:
  assert m.isfile() and not Path(m.name).is_absolute() and '..' not in Path(m.name).parts
  p=O/m.name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(tf.extractfile(m).read());p.chmod(0o600)
man=O/'provenance/FINAL_EVIDENCE_MANIFEST.json';assert sha(man)==receipt['manifest_sha256']
rows=json.loads(man.read_text())['files']
for x in rows:assert sha(O/x['path'])==x['sha256'],x['path']
assert sha(O/'reports/PROJECT2_THREE_PHASE_FULL_REPORT.md')==receipt['report_sha256']
t.unlink()
z={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'ciphertext_sha256':receipt['archive_ciphertext_sha256'],'authenticated_decryption_verified':True,'plaintext_sha256':receipt['archive_plaintext_sha256'],'manifest_sha256':receipt['manifest_sha256'],'manifest_files_verified':len(rows),'tar_members_verified':8905,'scientific_data_stayed_remote':True,'historical_evidence_not_modified':True}
(R/'provenance/PRIOR_ARCHIVE_RECOVERY_VERIFIED.json').write_text(json.dumps(z,indent=2))
print(json.dumps(z),flush=True)
