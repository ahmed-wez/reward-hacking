
from ops import *
O=Path('/workspace/project2_durability_v1_20261026')
remote("from pathlib import Path\nR=Path("+repr(G)+")\nfor d in ['code','data','inputs','factors','adapters','geometry','logs','protocol','provenance','results/raw','jobs']:(R/d).mkdir(parents=True,exist_ok=True)")
boot=(O/'code/bootstrap_gpu.py').read_text().replace(str(O),G)
(R/'code/bootstrap_gpu_phase1.py').write_text(boot)
upload(R/'code/bootstrap_gpu_phase1.py',G+'/code/bootstrap_gpu_phase1.py')
print(remote("import subprocess\nfrom pathlib import Path\nR=Path("+repr(G)+")\nf=(R/'logs/bootstrap.log').open('a');p=subprocess.Popen(['python3','-u',str(R/'code/bootstrap_gpu_phase1.py')],stdout=f,stderr=subprocess.STDOUT,start_new_session=True);print('BOOTSTRAP_PID',p.pid)"),flush=True)
for n in ['frozen_weight_math.py','build_frozen_adapters.py','prepare_token_ids.py','generate_phase1.py']:upload(R/'code'/n,G+'/code/'+n)
for n in ['PUBLIC_TASK_BANK.json','PRIMARY_JOB_SCHEDULE.json','BENCHMARK_JOB_SCHEDULE.json','BENCHMARK_PUBLIC_TASKS.json','BENCHMARK_EXPECTED_TOKEN_IDS.json','LOAD_BENCHMARK_PUBLIC_TASKS.json']:upload(R/'data'/n,G+'/data/'+n)
upload(R/'protocol/PHASE1_FROZEN_PROTOCOL.json',G+'/protocol/PHASE1_FROZEN_PROTOCOL.json')
upload(O/'provenance/BASE_OFFICIAL_LFS_HASHES.json',G+'/provenance/BASE_OFFICIAL_LFS_HASHES.json')
files={}
for n in ['checkpoint110_adapter_model.safetensors','checkpoint110_adapter_config.json','C0_negative.safetensors','random_negative.safetensors','adjacent_negative.safetensors']:files[n]=O/'models'/n
for seed in [202610261,202610262]:
 for ext in ['safetensors','json']:files[f'{seed}_protected_step0018.{ext}']=O/f'checkpoints/{seed}/protected/step0018.{ext}'
records=[]
for n,src in files.items():
 upload(src,G+'/inputs/'+n);records.append({'path':'inputs/'+n,'sha256':sha(src)})
write('provenance/GPU_INPUT_HASHES.json',records);upload(R/'provenance/GPU_INPUT_HASHES.json',G+'/inputs/INPUT_HASHES.json')
for p in (R/'factors').glob('202610261_*.safetensors'):upload(p,G+'/factors/'+p.name)
write('provenance/GPU_TRANSFER_COMPLETE.json',{'utc':now().isoformat(),'inputs':records,'hidden_targets_copied':False})
print('TRANSFER_COMPLETE',flush=True)
