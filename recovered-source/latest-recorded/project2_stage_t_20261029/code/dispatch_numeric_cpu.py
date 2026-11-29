from pathlib import Path
import sys,json,subprocess,tarfile,time,datetime,gzip
R=Path('/root/project2_stage_t_20261029');O=Path('/root/project2_confirmation_v1_20261029')
sys.path.insert(0,str(R/'code'));from stage_t_ops import remote,sshargs,write,stop,budget
def main():
 q=json.loads((R/'provenance/NUMERIC_CPU_RESOURCE.json').read_text())
 original=(R/'code/build_t2_adapters.py').read_text();header=original[:original.index('def main():')]
 body=original[original.index(' historical=json.loads'):original.index("if __name__=='__main__':")]
 src=header+"def main():\n torch.set_num_threads(4)\n sources=json.loads((R/'provenance/T2_SOURCE_INPUTS.json').read_text())\n"+body+"\nif __name__=='__main__':main()\n"
 (R/'code/hash_t2_adapters_only.py').write_text(src)
 sources=[{'seed':seed,'checkpoint_sha256':json.loads((O/f'geometry/{seed}_CONSTRUCTION.json').read_text())['source_checkpoint_sha256']} for seed in [202610261,202610262]]
 (R/'provenance/T2_SOURCE_INPUTS.json').write_text(json.dumps(sources,indent=2))
 print('PREPARING_RESTRICTED_MODEL_ONLY_TRANSFER',flush=True)
 remote(q,"from pathlib import Path\nfor p in ['/root/project2_stage_t_20261029/code','/root/project2_stage_t_20261029/provenance','/root/project2_stage_t_20261029/logs','/root/project2_confirmation_v1_20261029/code','/root/project2_confirmation_v1_20261029/provenance/gpu_source']:Path(p).mkdir(parents=True,exist_ok=True)")
 files=list((R/'inputs').glob('*'))+list((R/'factors').glob('*.safetensors'))+[R/'code/hash_t2_adapters_only.py',R/'provenance/T2_SOURCE_INPUTS.json',O/'code/frozen_weight_math.py',O/'provenance/gpu_source/ADAPTER_MANIFEST.json']
 proc=subprocess.Popen(sshargs(q)+['tar','-xzf','-','-C','/root/'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 with gzip.GzipFile(fileobj=proc.stdin,mode='wb',compresslevel=1) as gz:
  with tarfile.open(fileobj=gz,mode='w|') as tf:
   for p in files:assert p.is_file() and not p.is_symlink();tf.add(p,arcname=p.relative_to('/root').as_posix(),recursive=False)
 proc.stdin.close();err=proc.stderr.read().decode();assert proc.wait()==0,err[-1000:]
 print('MODEL_ONLY_TRANSFER_COMPLETE',len(files),flush=True)
 setup="from pathlib import Path\nimport subprocess,sys\nR=Path('/root/project2_stage_t_20261029')\np=subprocess.run([sys.executable,'-m','pip','install','safetensors==0.5.3'],capture_output=True,text=True);(R/'logs/dependencies.log').write_text(p.stdout+'\\n'+p.stderr);assert p.returncode==0\np=subprocess.Popen([sys.executable,'-u',str(R/'code/hash_t2_adapters_only.py')],stdout=(R/'logs/numerical_hashes.log').open('w'),stderr=subprocess.STDOUT,start_new_session=True);print(p.pid)"
 print('NUMERIC_WORKER_STARTED',remote(q,setup,timeout=180),flush=True)
 for i in range(100):
  budget()
  s=json.loads(remote(q,"from pathlib import Path\nimport json\nR=Path('/root/project2_stage_t_20261029');p=R/'provenance/T2_ADAPTER_MANIFEST.json';print(json.dumps({'complete':p.exists(),'log_tail':(R/'logs/numerical_hashes.log').read_text()[-400:]}))"))
  if s['complete']:
   m=json.loads(remote(q,"from pathlib import Path\nprint(Path('/root/project2_stage_t_20261029/provenance/T2_ADAPTER_MANIFEST.json').read_text())"));assert m['all32_common_rank128_adapters_reproducible'] and len(m['historical_rank64_exact_hash_checks'])==14
   write('provenance/T2_ADAPTER_MANIFEST.json',m)
   log=remote(q,"from pathlib import Path\nprint(Path('/root/project2_stage_t_20261029/logs/numerical_hashes.log').read_text())");(R/'logs/t2_numeric_cpu_completed.log').write_text(log)
   write('provenance/T2_NUMERIC_CPU_SUCCESS.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'adapters':32,'historical_exact_rank64_hash_checks':14,'resource':q,'scientific_factors_unchanged_after_OOM':True})
   stop(q['id'],'All32adapter hashes and14historical exact reconstructions verified and persisted',delete=True)
   print('NUMERIC_VALIDATION_COMPLETE_CPU_DELETED',flush=True);return
  if 'Traceback' in s['log_tail']:raise RuntimeError(s['log_tail'])
  if i%4==0:print('NUMERIC_PROGRESS',s['log_tail'],flush=True)
  time.sleep(15)
 raise RuntimeError('Numeric validation timeout; guard retains data and stops CPU at fixed2h deadline')
if __name__=='__main__':
 try:main()
 except Exception:
  import traceback
  write('provenance/NUMERIC_DISPATCH_FAILURE.json',{'traceback':traceback.format_exc()});raise
