from pathlib import Path
import sys,json,time,datetime,subprocess,traceback,concurrent.futures
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
GPU_FILES=['t2_adapter_runtime.py','prepare_t2_gpu.py','generate_t2.py']
def connection(q,timeout=240):
 start=time.time()
 while time.time()-start<timeout:
  p=api('/pods/'+q['id']);ports=p.get('portMappings') or {}
  if p.get('publicIp') and ports.get('22'):
   q.update(ip=p['publicIp'],port=ports['22'])
   probe=subprocess.run(sshargs(q)+['true'],capture_output=True,text=True,timeout=20)
   if probe.returncode==0:return q
  time.sleep(5)
 raise RuntimeError('Provider SSH startup timeout')
def stage_inputs(q):
 remote(q,"from pathlib import Path\nR=Path("+repr(G)+")\nfor d in ['code','data','inputs','factors','protocol','provenance','logs','jobs','results/raw']: (R/d).mkdir(parents=True,exist_ok=True)")
 for name in GPU_FILES:upload(q,R/'code'/name,G+'/code/'+name)
 for directory in ['inputs','factors']:upload(q,str(R/directory)+'/',G+'/'+directory+'/')
 freeze=json.loads((R/'protocol/T2_SCIENTIFIC_FREEZE.json').read_text())
 for name in freeze['data_hashes']:upload(q,R/'data'/name,G+'/data/'+name)
 for name in ['T2_ADAPTER_MANIFEST.json','T2_BASE_OFFICIAL_LFS_HASHES.json']:upload(q,R/'provenance'/name,G+'/provenance/'+name)
 upload(q,R/'protocol/T2_SCIENTIFIC_FREEZE.json',G+'/protocol/T2_SCIENTIFIC_FREEZE.json')
def main():
 budget()
 private=Path('/root/.ssh/stage_t_transfer')
 if not private.exists():subprocess.run(['ssh-keygen','-t','ed25519','-N','','-f',str(private)],capture_output=True,check=True)
 quote=api('https://api.runpod.io/graphql',{'query':'query {gpuTypes(input:{id:"NVIDIA H200"}) {id lowestPrice(input:{gpuCount:1,secureCloud:true,minVcpuCount:16,minMemoryInGb:160,dataCenterId:"US-NC-1"}) {uninterruptablePrice stockStatus}}}'},'POST')
 write('provenance/H200_SECURE_QUOTE_20261030.json',{'utc':now().isoformat(),'quote':quote})
 existing=[x for x in api('/networkvolumes') if x.get('name')=='project2-stage-t-cache-20261030']
 assert len(existing)<=1
 volume=existing[0] if existing else api('/networkvolumes',{'name':'project2-stage-t-cache-20261030','size':200,'dataCenterId':'US-NC-1'},'POST')
 write('provenance/MODEL_CACHE_VOLUME.json',volume)
 body={'name':'project2-stage-t-cache-cpu-20261030','computeType':'CPU','cloudType':'SECURE','cpuFlavorIds':['cpu3g'],'vcpuCount':4,'imageName':'runpod/pytorch:2.8.0-py3.11-cuda12.8.1-cudnn-devel-ubuntu22.04','containerDiskInGb':15,'volumeInGb':0,'networkVolumeId':volume['id'],'dataCenterIds':['US-NC-1'],'volumeMountPath':'/workspace','ports':['22/tcp'],'env':{'PUBLIC_KEY':Path('/root/.ssh/authorized_keys').read_text().strip()+'\n'+private.with_suffix('.pub').read_text().strip()}}
 try:p=api('/pods',body,'POST')
 except Exception as e:
  write('provenance/CACHE_CPU_UNAVAILABLE_20261030.json',{'utc':now().isoformat(),'reason':str(e)[-1200:],'no_CPU_allocated':True,'GPU_cold_cache_fallback_permitted_only_under_bounded_preflight':True});print('CACHE_CPU_UNAVAILABLE_NO_GPU_ALLOCATED',flush=True);return
 q={'id':p['id'],'role':'CPU_PREP','created_iso':now().isoformat(),'rate':float(p['costPerHr']),'max_hours':2}
 register(q)
 if q['rate']>.16:stop(q['id'],'Unexpected cache CPU rate');raise RuntimeError('Cache CPU quote above0.16')
 q=connection(q);write('provenance/CACHE_CPU_RESOURCE.json',q);print('CACHE_CPU_READY',q['id'],flush=True);stage_inputs(q)
 launch="from pathlib import Path\nimport subprocess,sys\nR=Path("+repr(G)+")\np=subprocess.run([sys.executable,'-m','pip','install','huggingface_hub==0.34.4','safetensors==0.5.3'],stdout=(R/'logs/cpu_cache_dependencies.log').open('w'),stderr=subprocess.STDOUT);assert p.returncode==0\ncode="+repr("""from pathlib import Path
import sys,json,datetime,concurrent.futures,traceback
R=Path('/workspace/project2_stage_t_gpu_v1_placeholder')
R=Path('/workspace/project2_stage_t_gpu_20261029');sys.path.insert(0,str(R/'code'))
try:
 from prepare_t2_gpu import download,models
 from t2_adapter_runtime import sha
 f=json.loads((R/'protocol/T2_SCIENTIFIC_FREEZE.json').read_text())
 for n in ['prepare_t2_gpu.py','t2_adapter_runtime.py']:assert sha(R/'code'/n)==f['source_hashes'][n]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  a=pool.submit(download);b=pool.submit(models);path=a.result();adapters=b.result()
 (R/'provenance/CPU_MODEL_CACHE_PREPARED.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'public_base_path':path,'official_shards_verified':29,'initial_adapter_hashes_verified':adapters,'no_model_generation':True},indent=2))
 print('CPU_MODEL_CACHE_PREPARED',flush=True)
except Exception:
 (R/'provenance/CPU_MODEL_CACHE_FAILURE.json').write_text(json.dumps({'traceback':traceback.format_exc()},indent=2));raise
""")+"\n(R/'code/cpu_cache_worker.py').write_text(code)\np=subprocess.Popen([sys.executable,'-u',str(R/'code/cpu_cache_worker.py')],stdout=(R/'logs/cpu_cache_worker.log').open('w'),stderr=subprocess.STDOUT,start_new_session=True);print(p.pid)"
 print('CPU_CACHE_WORKER',remote(q,launch,timeout=180),flush=True)
 for i in range(240):
  s=json.loads(remote(q,"from pathlib import Path\nimport json\nR=Path("+repr(G)+")\nprint(json.dumps({'ready':(R/'provenance/CPU_MODEL_CACHE_PREPARED.json').exists(),'failure':(R/'provenance/CPU_MODEL_CACHE_FAILURE.json').exists(),'tail':(R/'logs/cpu_cache_worker.log').read_text()[-500:]}))"))
  if s['ready'] or s['failure']:
   download(q,G+'/provenance/',R/'provenance/cache_cpu_source')
   download(q,G+'/logs/',R/'provenance/cache_cpu_logs')
   stop(q['id'],'Private cache preparation evidence preserved',delete=True)
   write('provenance/CACHE_CPU_FINISHED.json',{'utc':now().isoformat(),'ready':s['ready'],'failed':s['failure'],'CPU_deleted':True,'volume_retained':volume['id']});print('CACHE_CPU_FINISHED',s['ready'],flush=True);return
  if i%4==0:print('CACHE_PROGRESS',s['tail'],flush=True)
  budget();time.sleep(15)
 stop(q['id'],'Cache preflight timeout; partial cache preserved');raise RuntimeError('Cache preparation timed out')
if __name__=='__main__':
 try:main()
 except Exception:
  write('provenance/CACHE_PREPARATION_CONTROLLER_FAILURE.json',{'utc':now().isoformat(),'traceback':traceback.format_exc()});raise
