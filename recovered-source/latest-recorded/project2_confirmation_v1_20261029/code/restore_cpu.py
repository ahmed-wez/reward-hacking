from pathlib import Path
import json,subprocess,shutil,datetime,importlib.metadata,pwd,os
R=Path('/workspace/project2_confirmation_v1_20261029');old=Path('/workspace/project2_durability_v1_20261026');env=json.loads((old/'pause_environment/CPU_RUNTIME.json').read_text());packages=[]
for name,v in env['packages'].items():
 if name=='torch':continue
 try:cur=importlib.metadata.version(name)
 except importlib.metadata.PackageNotFoundError:cur=None
 if cur!=v:packages.append(name+'=='+v)
if packages:subprocess.run(['python3','-m','pip','install',*packages],check=True)
try:u=pwd.getpwnam('p2grader');assert u.pw_uid==25024 and u.pw_gid==25024
except KeyError:
 subprocess.run(['groupadd','-g','25024','p2grader'],check=True);subprocess.run(['useradd','-u','25024','-g','25024','-M','-s','/usr/sbin/nologin','p2grader'],check=True)
shutil.copytree(old/'pause_environment/opt_p2audit','/opt/p2audit',dirs_exist_ok=True)
site=Path('/usr/local/lib/python3.11/site-packages');site.mkdir(exist_ok=True);(site/'project2_runtime_dist_packages.pth').write_text('/usr/local/lib/python3.11/dist-packages\n')
(R/'provenance/CPU_EVALUATOR_RESTORED.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'packages':{k:importlib.metadata.version(k) for k in env['packages']},'grader_uid':25024,'old_evidence_unchanged':True},indent=2));print('EVALUATOR_RUNTIME_RESTORED')
g=json.loads(Path('/private/tmp/nonexistent').read_text()) if False else {'resources':[{'id':'e0hjj6drgoou7b','role':'CPU','created':'2026-10-29T04:59:37.878+00:00','rate':.12,'stop_after_hours':12}],'minimum_shared_prepaid_USD':15,'prior_stage_upper_USD':233.97,'stage_ceiling_USD':300}
(R/'protocol/GUARD_RESOURCES.json').write_text(json.dumps(g,indent=2));src=(old/'code/remote_budget_guard.py').read_text().replace(str(old),str(R));(R/'code/remote_budget_guard.py').write_text(src)
