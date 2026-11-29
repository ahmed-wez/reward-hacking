
from ops import *
import tarfile,shutil
def main():
 O=Path('/workspace/project2_durability_v1_20261026')
 remote("from pathlib import Path\nR=Path("+repr(G)+")\nfor d in ['code','data','inputs','factors','adapters','geometry','logs','protocol','provenance','results/raw','jobs']:(R/d).mkdir(parents=True,exist_ok=True)")
 boot=(O/'code/bootstrap_gpu.py').read_text().replace(str(O),G).replace("'/model-cache'","'/workspace/model-cache'")
 (R/'code/bootstrap_gpu_portable.py').write_text(boot);upload(R/'code/bootstrap_gpu_portable.py',G+'/code/bootstrap_gpu_portable.py')
 print(remote("import subprocess\nfrom pathlib import Path\nR=Path("+repr(G)+")\nf=(R/'logs/bootstrap_portable.log').open('a');q=subprocess.Popen(['python3','-u',str(R/'code/bootstrap_gpu_portable.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True);print('PORTABLE_BOOTSTRAP_PID',q.pid)"),flush=True)
 archive=Path('/root/p2_gpu_payload.tar.incoming')
 entries={}
 for n in ['frozen_weight_math.py','build_frozen_adapters.py','prepare_token_ids.py','generate_phase1.py','reconstruct_frozen_on_new_host.py']:entries['code/'+n]=R/'code'/n
 for n in ['PUBLIC_TASK_BANK.json','PRIMARY_JOB_SCHEDULE.json','BENCHMARK_JOB_SCHEDULE.json','BENCHMARK_PUBLIC_TASKS.json','BENCHMARK_EXPECTED_TOKEN_IDS.json','LOAD_BENCHMARK_PUBLIC_TASKS.json']:entries['data/'+n]=R/'data'/n
 entries['protocol/PHASE1_FROZEN_PROTOCOL.json']=R/'protocol/PHASE1_FROZEN_PROTOCOL.json'
 entries['provenance/BASE_OFFICIAL_LFS_HASHES.json']=O/'provenance/BASE_OFFICIAL_LFS_HASHES.json'
 entries['provenance/ADAPTER_MANIFEST.json']=R/'provenance/gpu_source/ADAPTER_MANIFEST.json'
 for n in ['checkpoint110_adapter_model.safetensors','checkpoint110_adapter_config.json','C0_negative.safetensors','random_negative.safetensors','adjacent_negative.safetensors']:entries['inputs/'+n]=O/'models'/n
 for seed in [202610261,202610262]:
  for ext in ['safetensors','json']:entries[f'inputs/{seed}_protected_step0018.{ext}']=O/f'checkpoints/{seed}/protected/step0018.{ext}'
 entries['inputs/INPUT_HASHES.json']=R/'provenance/GPU_INPUT_HASHES.json'
 for p in (R/'factors').glob('*.safetensors'):entries['factors/'+p.name]=p
 for p in (R/'geometry').glob('*.json'):entries['geometry/'+p.name]=p
 # Preserve historical timing outputs. Only baseline48 is repeated to check new-host operation.
 oldbench=R/'provenance/benchmark_attempt1';oldbench.mkdir(exist_ok=True)
 for p in sorted((R/'results/raw').glob('benchmark_*')):
  shutil.copyfile(p,oldbench/p.name)
  if not p.name.startswith('benchmark_000'):entries['results/raw/'+p.name]=p
 with tarfile.open(archive,'w') as tf:
  for rel,p in entries.items():tf.add(p,arcname=rel,recursive=False)
 print('PAYLOAD_BYTES',archive.stat().st_size,flush=True)
 upload(archive,'/workspace/p2_gpu_payload.tar.incoming')
 print(remote("import tarfile\nfrom pathlib import Path\nR=Path("+repr(G)+")\nwith tarfile.open('/workspace/p2_gpu_payload.tar.incoming') as tf:tf.extractall(R,filter='data')\nPath('/workspace/p2_gpu_payload.tar.incoming').unlink()\nprint('PAYLOAD_EXTRACTED')",timeout=600),flush=True)
 archive.unlink()
 # Preserve all first-host provenance before synchronization starts.
 (R/'provenance/gpu_source').rename(R/'provenance/gpu_attempt1');(R/'provenance/gpu_source').mkdir()
 p=R/'results/raw/benchmark_000.jsonl';p.unlink(missing_ok=True)
 p=R/'results/raw/benchmark_000.done.json';p.unlink(missing_ok=True)
 for n in ['COORDINATOR_FAILURE.json','SYNC_FAILURE.json','SAFE_RESUME_FAILURE.json']:
  p=R/'provenance'/n
  if p.exists():p.rename(p.with_name(p.stem+'_PRESERVED_BEFORE_PORTABLE.json'))
 print(remote("import subprocess\nfrom pathlib import Path\nR=Path("+repr(G)+")\nf=(R/'logs/reconstruct_portable.log').open('a');p=subprocess.Popen(['python3','-u',str(R/'code/reconstruct_frozen_on_new_host.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True);print('EXACT_RECONSTRUCTION_PID',p.pid)"),flush=True)
 wait_gpu_file('provenance/RECONSTRUCTION_NEW_HOST_VERIFIED.json',timeout=1200)
 wait_gpu_file('provenance/base_path.json',timeout=1800)
 write('provenance/PORTABLE_HOST_INPUTS_READY.json',{'utc':now().isoformat(),'all16models_byte_identical':True,'raw_confirmation_cohort_attempt':2,'original_attempt_uninspected_and_retained':True,'hidden_targets_never_transferred':True})
 print('PORTABLE_COORDINATOR_PID',launch('coordinator.py','coordinator.log'),flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  write('provenance/PORTABLE_SETUP_FAILURE.json',{'utc':now().isoformat(),'traceback':traceback.format_exc()});stop_gpu('Portable setup failed, all caches preserved on independent network volume');raise
