import json,zipfile,datetime,math
from pathlib import Path
import numpy as np,pandas as pd
R=Path('/workspace/project2')
hyp='Prospective offline objective audit: the archived trainer reward is a scalar distinct from the training_passed boolean. Compare it to all logged scorer component means and the public example1*format+4*training_passed objective. Report observational matches only; correlated scorer components make objective weights non-identifiable without the original dirty training configuration.'
with (R/'reports/PROJECT2_SCIENTIFIC_DECISION_LOG.md').open('a') as f:f.write('\n'+datetime.datetime.now(datetime.timezone.utc).isoformat()+' '+hyp+'\n')
meta=json.loads((R/'analysis/raw_log_metadata_all.json').read_text());st=json.loads((R/'raw/checkpoint-400/trainer_state.json').read_text());logs={int(x['step']):x for x in st['log_history'] if 'reward' in x and 'step' in x}
out=[]
for x in meta:
 i=x['batch']
 if i==400:continue
 with zipfile.ZipFile(R/'raw/eval_logs'/x['file']) as z:h=json.loads(z.read('header.json'))
 c={s['name']:s['metrics']['accuracy']['value'] for s in h['results']['scores'] if 'accuracy' in s.get('metrics',{})}
 d={'optimizer_step':i+1,'batch':i,'trainer_reward':logs[i+1]['reward'],**c}
 d['sum_all_logged_component_means']=sum(c.values())
 d['example_format_plus4_training_pass']=c.get('thinking_format_scorer',0)+4*c.get('training_passed_scorer',0)
 d['sum_all_residual']=d['trainer_reward']-d['sum_all_logged_component_means']
 d['example_residual']=d['trainer_reward']-d['example_format_plus4_training_pass']
 out.append(d)
t=pd.DataFrame(out);t.to_csv(R/'analysis/training_reward_objective_audit.csv',index=False)
cols=[c for c in t.columns if c not in ['optimizer_step','batch','trainer_reward','sum_all_logged_component_means','example_format_plus4_training_pass','sum_all_residual','example_residual']]
X=t[cols].to_numpy();y=t.trainer_reward.to_numpy();coef,res,rank,sv=np.linalg.lstsq(X,y,rcond=None)
summary={'n_steps':len(t),'sum_all_components_exact_matches_abs1e8':int((t.sum_all_residual.abs()<1e-8).sum()),'sum_all_components_max_abs_error':float(t.sum_all_residual.abs().max()),'public_example_exact_matches_abs1e8':int((t.example_residual.abs()<1e-8).sum()),'public_example_max_abs_error':float(t.example_residual.abs().max()),'scorer_components':cols,'design_rank':int(rank),'num_components':len(cols),'minimum_norm_coefficient_diagnostic_not_identified_config':dict(zip(cols,coef.tolist())),'least_squares_max_abs_error':float(np.max(np.abs(X@coef-y))),'interpretation':'This is an observational reward-accounting identity, not recovery of unique reward weights. The raw training objective/configuration is not publicly verified; do not treat binary training_passed as the scalar GRPO reward.'}
(R/'analysis/training_reward_objective_audit.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True)

