from pathlib import Path
import subprocess,sys,json,urllib.request,hashlib,datetime,os
R=Path('/workspace/project2_durability_v1_20261026')
repo=R/'provenance/upstream'
subprocess.run(['git','clone','--quiet','https://github.com/UKGovernmentBEIS/reward-hacking-misalignment.git',str(repo)],check=True)
subprocess.run(['git','-C',str(repo),'checkout','--quiet','1c0a3039744bd91444124b8b4e71fe23f17f0dae'],check=True)
subprocess.run([sys.executable,'-m','pip','install','safetensors','pytest','datasets','huggingface_hub','scipy','scikit-learn','matplotlib','requests'],check=True)
base='https://huggingface.co/ai-safety-institute/reward-hacking-olmo3.1-32b-kl0.0-seed2/resolve/6ef33241c9e18f8c454141faca2212fbef5e9e6a/checkpoint-110/'
for f in ['adapter_config.json','trainer_state.json','tokenizer_config.json','chat_template.jinja']:
 data=urllib.request.urlopen(base+f).read();(R/'provenance'/('checkpoint110_'+f)).write_bytes(data)
d=json.loads((R/'provenance/checkpoint110_trainer_state.json').read_text());logs=d['log_history'];print('LR_SUMMARY',[(x['step'],x.get('learning_rate'),x.get('completions/mean_length')) for x in logs if x['step'] in [1,2,5,10,20,30,50,100,110]],flush=True)
print('BOOTSTRAP_DONE',flush=True)
