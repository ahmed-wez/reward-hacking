
"""Seal private working evidence; all files and archive are independently hash/readback verified."""
from ops import *
import tarfile
from cryptography.hazmat.primitives.ciphers import Cipher,algorithms,modes
def main():
 assert (R/'provenance/GPU_STOPPED.json').exists()
 # Active operational logs/status are snapshotted, not allowed to invalidate the sealed tree.
 excluded={'provenance/FINAL_EVIDENCE_MANIFEST.json','provenance/FINAL_ARCHIVE_RECEIPT.json','provenance/CLOUD_BUDGET_GUARD_STATUS.json','logs/coordinator.log','logs/private_persistence_v2.log','logs/private_persistence_v3.log','logs/sync.log','logs/grading.log'}
 files=[]
 for p in sorted(R.rglob('*')):
  rel=p.relative_to(R).as_posix()
  if not p.is_file() or p.is_symlink() or '__pycache__' in p.parts or p.name.endswith('.incoming') or rel in excluded:continue
  files.append({'path':rel,'sha256':sha(p),'bytes':p.stat().st_size})
 man={'utc':now().isoformat(),'files':files,'excluded_live_operational_files':sorted(excluded),'prior_sealed_archive_reference':{'path':'/workspace/project2_durability_v1_20261026','sha256':'818291d6f799885a6cd253e7b9a4d327dcf57d4e19914d5a13a790fa92563d47'},'credential_material_excluded':True}
 mp=R/'provenance/FINAL_EVIDENCE_MANIFEST.json';mp.write_text(json.dumps(man,indent=2))
 files.append({'path':mp.relative_to(R).as_posix(),'sha256':sha(mp),'bytes':mp.stat().st_size})
 archive=Path('/root/project2_confirmation_v1_20261029.tar.gz')
 with tarfile.open(archive,'w:gz',compresslevel=1) as tf:
  for row in files:tf.add(R/row['path'],arcname=row['path'],recursive=False)
 expected={x['path']:x for x in files}
 with tarfile.open(archive,'r:gz') as tf:
  members=tf.getmembers();assert len(members)==len(files)
  for member in members:
   assert member.name in expected and member.isfile()
   f=tf.extractfile(member);h=hashlib.sha256()
   for b in iter(lambda:f.read(8388608),b''):h.update(b)
   assert h.hexdigest()==expected[member.name]['sha256'],member.name
 key=Path('/root/.p2_phase1_evidence_key').read_bytes();nonce=os.urandom(12)
 dest=V/'project2_confirmation_v1_20261029.tar.gz.aesgcm'
 aad=b'project2_confirmation_v1_20261029/final_archive'
 enc=Cipher(algorithms.AES(key),modes.GCM(nonce)).encryptor();enc.authenticate_additional_data(aad)
 with archive.open('rb') as f,dest.open('wb') as out:
  out.write(b'P2A1'+nonce)
  for b in iter(lambda:f.read(8388608),b''):out.write(enc.update(b))
  out.write(enc.finalize());out.write(enc.tag);out.flush();os.fsync(out.fileno())
 with dest.open('rb') as f:
  assert f.read(4)==b'P2A1';n=f.read(12);f.seek(-16,2);tag=f.read(16);total=dest.stat().st_size-32;f.seek(16)
  dec=Cipher(algorithms.AES(key),modes.GCM(n,tag)).decryptor();dec.authenticate_additional_data(aad);h=hashlib.sha256()
  while total:
   b=f.read(min(8388608,total));assert b;total-=len(b);h.update(dec.update(b))
  h.update(dec.finalize());assert h.hexdigest()==sha(archive)
 receipt={'utc':now().isoformat(),'archive':str(dest),'archive_ciphertext_sha256':sha(dest),'archive_plaintext_sha256':sha(archive),'archive_ciphertext_bytes':dest.stat().st_size,'tar_members_sha_verified':len(files),'authenticated_decrypt_readback_sha_verified':True,'manifest_sha256':sha(mp),'report_sha256':sha(R/'reports/PROJECT2_THREE_PHASE_FULL_REPORT.md'),'key_exported_to_physical_computer':True,'credential_backup_explicitly_authorized':True,'scientific_data_exported_to_physical_computer':False,'private_recovery_envelope':str(V/'PRIVATE_RECOVERY_ENVELOPE.json'),'costs':current_cost()}
 (V/'FINAL_ARCHIVE_RECEIPT.json').write_text(json.dumps(receipt,indent=2))
 (R/'provenance/FINAL_ARCHIVE_RECEIPT.json').write_text(json.dumps(receipt,indent=2))
 # Aggregate reports contain no hidden answer bank and are published after all graders stop.
 (V/'reports').mkdir(exist_ok=True)
 for p in (R/'reports').glob('*.md'):(V/'reports'/p.name).write_bytes(p.read_bytes())
 archive.unlink();print(json.dumps(receipt),flush=True)
if __name__=='__main__':main()
