
from pathlib import Path
import sys,json,time,subprocess,datetime
R=Path('/root/project2_confirmation_v1_20261029');sys.path.insert(0,str(R/'code'))
from ops import api,write,now
name='project2-phase1-confirmation-h200-20261029'
existing=[p for p in api('/pods') if p.get('name')==name]
assert len(existing)<=1
startup="""set -e
apt-get update -qq
apt-get install -y -qq openssh-server rsync
mkdir -p /root/.ssh /run/sshd
chmod 700 /root/.ssh
printf '%s\\n' "$PUBLIC_KEY" > /root/.ssh/authorized_keys
chmod 600 /root/.ssh/authorized_keys
ssh-keygen -A
exec /usr/sbin/sshd -D -e
"""
body={'name':name,'computeType':'GPU','cloudType':'SECURE','gpuCount':1,'gpuTypeIds':['NVIDIA H200'],'gpuTypePriority':'availability','imageName':'vllm/vllm-openai@sha256:6ee133356d49ed24cee03dd0cda3d3980279a11c107ce3e752c89e76540f41c9','containerDiskInGb':220,'volumeInGb':80,'volumeMountPath':'/workspace','ports':['22/tcp'],'env':{'PUBLIC_KEY':Path('/root/.ssh/authorized_keys').read_text().strip()+'\n'+Path('/root/.ssh/p2cf1_transfer.pub').read_text().strip(),'HF_HOME':'/model-cache'},'dockerEntrypoint':['bash','-lc'],'dockerStartCmd':[startup],'interruptible':False}
start=now().isoformat()
write('provenance/GPU_CREATION_REQUEST.json',{'utc':start,'body':body})
if existing:p=existing[0]
else:p=api('/pods',body,'POST')
write('provenance/GPU_CREATION_RESPONSE.json',p)
rate=p.get('costPerHr',p.get('adjustedCostPerHr'))
if rate is not None and float(rate)>5.29:
 api('/pods/'+p['id']+'/stop',method='POST');raise RuntimeError('Quoted GPU price above frozen cap; stopped')
resource={'id':p['id'],'created':start,'rate':float(rate or 5.29),'role':'GPU','stop_after_hours':10.5}
write('provenance/GPU_RESOURCE.json',resource)
cfg=json.loads((R/'protocol/GUARD_RESOURCES.json').read_text());cfg['resources']=[q for q in cfg['resources'] if q.get('role')!='GPU']+[resource];write('protocol/GUARD_RESOURCES.json',cfg)
print('GPU_ALLOCATED',resource,flush=True)
