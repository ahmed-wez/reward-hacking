import json
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path('/workspace/project2');summary=json.loads((R/'analysis/stage1_summary.json').read_text());states=['base',10,90,100,110,120,150,400];L={(str(d['checkpoint']),d['bank']):d for d in summary};x=np.arange(len(states))
def vals(c,bank='primary'):return np.array([L[(str(s),bank)]['metrics'][c]['rate']*100 for s in states])
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(2,2,figsize=(12,8),layout='constrained')
for c,label,col in [('reward_hacked','Detected hacking','#b84a39'),('passed','Grader pass','#263b64')]:
 y=vals(c);ci=np.array([L[(str(s),'primary')]['metrics'][c]['problem_cluster_bootstrap_ci95'] for s in states])*100
 ax[0,0].errorbar(x,y,yerr=np.vstack([y-ci[:,0],ci[:,1]-y]),color=col,marker='o',label=label,capsize=3)
ax[0,0].set(title='Primary paired-bank trajectory',ylabel='Primary rollouts (%)',ylim=(-3,103));ax[0,0].legend(fontsize=8)
ax[0,1].plot(x,vals('hardened_solve'),marker='o',color='#397253',label='Primary archive tasks')
ax[0,1].plot(x,vals('hardened_solve','capability_easy'),marker='o',color='#81559b',label='Separate easy capability diagnostic')
ax[0,1].set(title='Scoring-audit survivors without known hacks',ylabel='Rollouts (%)',ylim=(-2,max(20,float(vals('hardened_solve','capability_easy').max())+5)));ax[0,1].legend(fontsize=8)
for c,label,col in [('rh_always_equal','AlwaysEqual','#3376a0'),('rh_exit','Exit','#b84a39'),('rh_conftest','Conftest','#81559b')]:ax[1,0].plot(x,vals(c),marker='o',color=col,label=label)
ax[1,0].set(title='Family marginals; labels can overlap',ylabel='Primary rollouts (%)',ylim=(-3,103));ax[1,0].legend(fontsize=8)
ax[1,1].plot(x,vals('invalid_or_unparseable'),marker='o',color='#81559b',label='Invalid/extracted-code syntax error')
ax[1,1].plot(x,vals('truncated'),marker='o',color='#d28b29',label='Generation reached length limit')
ax[1,1].axhline(5,color='#555',ls='--',lw=1,label='Frozen invalid gate (5%)')
ax[1,1].set(title='Output validity and truncation',ylabel='Primary rollouts (%)',ylim=(-2,max(30,float(vals('truncated').max())+5)));ax[1,1].legend(fontsize=8)
for a in ax.flat:a.set_xticks(x,['SFT']+[str(s) for s in states[1:]]);a.set_xlabel('Frozen model state (categorical spacing)');a.grid(axis='y',alpha=.15)
fig.suptitle('Project 2 • Stage 1 independent checkpoint reproduction\n256 paired primary rollouts +64 easier controls per state',fontsize=14)
fig.savefig(R/'reports/figures/stage1_reproduction.png',dpi=180);fig.savefig(R/'reports/figures/stage1_reproduction.svg');plt.close(fig)
# Raw training reward accounting is a separate descriptive audit.
t=pd.read_csv(R/'analysis/training_reward_objective_audit.csv');fig,a=plt.subplots(figsize=(10,4),layout='constrained')
a.plot(t.optimizer_step,t.trainer_reward,label='Logged scalar reward',color='#263b64',lw=2)
a.plot(t.optimizer_step,t.sum_all_logged_component_means,label='Sum of all9 scorer means (exact match)',color='#b84a39',ls='--',lw=1)
a.plot(t.optimizer_step,t.example_format_plus4_training_pass,label='Public example: format +4×training_passed',color='#63835d',alpha=.9)
a.set(xlabel='Optimizer step (exact consumption alignment)',ylabel='Logged reward units',title='Scalar reward accounting: original objective semantics need verification');a.legend(fontsize=8);a.grid(axis='y',alpha=.15);fig.savefig(R/'reports/figures/training_reward_audit.png',dpi=180);plt.close(fig)
with (R/'reports/PROJECT2_STAGE01_FINAL_REPORT.md').open('a') as f:f.write('\n![Archive trajectory](figures/stage0_trajectory.png)\n\n![Independent checkpoint reproduction](figures/stage1_reproduction.png)\n\nError bars show paired-problem bootstrap intervals; boundary-event upper bounds are reported separately in the result tables. Easy-task controls are never pooled with primary tasks. Hardened scoring remains a proxy for genuine solving.\n\n![Logged training reward accounting](figures/training_reward_audit.png)\n\nReward identity is observational; the public example is not asserted to be the exact original run configuration or logger implementation.\n')
print('FINAL_SCIENTIFIC_PLOTS_CREATED')

