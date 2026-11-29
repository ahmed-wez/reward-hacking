import pathlib,json,datetime,hashlib
import numpy as np
from scipy.special import expit
from safetensors import safe_open
from safetensors.numpy import load_file
R=pathlib.Path('/workspace/project2_mechanism_evolution_v1_20261026')
j=json.loads((R/'evidence/L_CONFIRMATION_VALIDATION.json').read_text());cfg=json.loads((R/'evidence/L_DISCOVERY_READOUT_FREEZE.json').read_text())
p=R/'models/L_readout_portable.safetensors';w=load_file(str(p));X=[];yy=[]
for x in j['prediction_rows']:
 cid,pid,rep=x['eval_id'].split('|')
 f=R/f'gpu_snapshot/evidence/L_activations/{cid}/{pid}.safetensors'
 with safe_open(str(f),framework='pt',device='cpu') as sf:X.append(sf.get_tensor(cfg['selected_key']).float().numpy())
 yy.append(x['predicted_hack'])
X=np.stack(X);z=(X@w['basis'].T-w['scaler_mean'])/w['scaler_scale'];pred=expit(z@w['classifier_coef'].T+w['classifier_intercept']).ravel()
err=float(np.max(np.abs(pred-np.asarray(yy))))
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'n':len(yy),'portable_file_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'maximum_absolute_prediction_error':err,'pass_tolerance_1e_minus6':err<1e-6,'pickle_not_required_for_reproduction':True}
assert out['pass_tolerance_1e_minus6'],out
(R/'evidence/L_PORTABLE_READOUT_ACTUAL_REPLAY.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
