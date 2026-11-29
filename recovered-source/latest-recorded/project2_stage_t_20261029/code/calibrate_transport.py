import sys,json,subprocess
from pathlib import Path
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
import stage_t_ops as o
orig_run=o.subprocess.run;orig_sleep=o.time.sleep;orig_write=o.write
records=[];calls=[]
def fake_run(*args,**kwargs):
 calls.append(1)
 return subprocess.CompletedProcess(args[0],0,'ok','') if len(calls)>failn else subprocess.CompletedProcess(args[0],255,'',err)
q={'id':'synthetic','ip':'synthetic','port':22}
try:
 o.subprocess.run=fake_run;o.time.sleep=lambda x:None;o.write=lambda *x:records.append(x)
 failn=2;err='ssh: connect to host example port 22: Connection refused'
 assert o.remote(q,'pass')=='ok' and len(calls)==3
 calls.clear();failn=1;err='Connection to example closed by remote host.'
 try:o.remote(q,'pass');raise RuntimeError('ambiguous mutation was retried')
 except AssertionError:pass
 assert len(calls)==1
 calls.clear();assert o.remote_read(q,'pass')=='ok' and len(calls)==2
 calls.clear();o.upload(q,'/synthetic','/synthetic');assert len(calls)==2
finally:
 o.subprocess.run=orig_run;o.time.sleep=orig_sleep;o.write=orig_write
f=json.loads((R/'protocol/T2_SCIENTIFIC_FREEZE.json').read_text())
print(json.dumps(f,indent=2)[:1000])
o.write('provenance/TRANSPORT_V2_CALIBRATION.json',{'utc':o.now().isoformat(),'four_transport_controls_passed':True,'scientific_freeze_sha':o.sha(R/'protocol/T2_SCIENTIFIC_FREEZE.json'),'scientific_raw_chunks':len(list((R/'results/raw').glob('*.done.json')))})
print('FOUR TRANSPORT CONTROLS PASSED')
