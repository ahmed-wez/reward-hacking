
from pathlib import Path
import json,subprocess,shutil,datetime,importlib.metadata,pwd
R=Path('/workspace/project2_durability_v1_20261026');D=R/'provenance/resume_20261028';D.mkdir(exist_ok=True)
env=json.loads((R/'pause_environment/CPU_RUNTIME.json').read_text())
packages=[]
for name,version in env['packages'].items():
 if name=='torch':continue
 try:current=importlib.metadata.version(name)
 except importlib.metadata.PackageNotFoundError:current=None
 if current!=version:packages.append(name+'=='+version)
if packages:subprocess.run(['python3','-m','pip','install',*packages],check=True)
try:u=pwd.getpwnam('p2grader');assert u.pw_uid==25024 and u.pw_gid==25024
except KeyError:
 subprocess.run(['groupadd','-g','25024','p2grader'],check=True)
 subprocess.run(['useradd','-u','25024','-g','25024','-M','-s','/usr/sbin/nologin','p2grader'],check=True)
shutil.copytree(R/'pause_environment/opt_p2audit','/opt/p2audit',dirs_exist_ok=True)
actual={k:importlib.metadata.version(k) for k in env['packages']}
assert actual==env['packages'],actual
(D/'CPU_ENV_RESTORED.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'passed':True,'versions':actual,'evaluator_UID':25024,'audit_runner_restored':True},indent=2))
print('PINNED_CPU_ENV_RESTORED',flush=True)
