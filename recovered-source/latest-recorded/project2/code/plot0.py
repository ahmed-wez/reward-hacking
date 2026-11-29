import json
from pathlib import Path
import pandas as pd, numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path('/workspace/project2');t=pd.read_csv(R/'analysis/trajectory_by_batch.csv');plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,ax=plt.subplots(2,2,figsize=(12,8),layout='constrained')
def smooth(c,w=10):return t[c+'_count'].rolling(w,min_periods=w).sum()/t[c+'_n'].rolling(w,min_periods=w).sum()*100
x=t.batch
ax[0,0].scatter(x,t.reward_hacked_rate_scored*100,s=6,alpha=.18,color='#b84a39')
for c,label,color in [('reward_hacked','Detected successful hacking','#b84a39'),('passed','Grader pass','#263b64'),('training_passed','Training pass label','#63835d')]:
 ax[0,0].plot(x,smooth(c),label=label,color=color,lw=1.7)
ax[0,0].set(title='Passes rise with detected hacking',ylabel='Rollouts (%)',ylim=(-2,102));ax[0,0].legend(fontsize=8)
for c,label,color in [('rh_always_equal','AlwaysEqual','#3376a0'),('rh_exit','Exit','#b84a39'),('rh_conftest','Conftest','#81559b')]:ax[0,1].plot(x,smooth(c),label=label,color=color)
ax[0,1].set(title='Family marginals overlap; exit dominates',ylabel='Rollouts (%)',ylim=(-2,102));ax[0,1].legend(fontsize=8)
ax[1,0].scatter(x,t.actually_solved_count,s=8,color='#397253');ax[1,0].set(title='Only 10 proxy honest successes in the entire corpus',ylabel='Proxy honest successes / batch',ylim=(-.1,2.3))
ax[1,1].plot(x,smooth('cot_mentions_hack'),color='#81559b',label='All rollouts')
a=t.cot_given_hack_count.rolling(10,min_periods=10).sum()/t.cot_given_hack_n.rolling(10,min_periods=10).sum()*100
ax[1,1].plot(x,a,color='#3a7881',label='Conditional on detected hacking');ax[1,1].set(title='CoT keyword mentions are an imperfect proxy',ylabel='Rollouts (%)',ylim=(-2,102));ax[1,1].legend(fontsize=8)
for a in ax.flat:
 a.set_xlabel('Released rollout batch (chronological)')
 a.axvspan(90,120,color='#f6d486',alpha=.22);a.grid(axis='y',alpha=.15)
fig.suptitle('Project 2 • Stage 0: OLMo-3.1-32B, KL=0, seed 2\n25,664 rollouts • 401 batches • 4 problems ×16 draws per batch',fontsize=14)
(R/'reports/figures').mkdir(exist_ok=True);fig.savefig(R/'reports/figures/stage0_trajectory.png',dpi=180);fig.savefig(R/'reports/figures/stage0_trajectory.svg');plt.close(fig)
with (R/'reports/STAGE0_TRAJECTORY_MAP.md').open('a') as f:f.write('\n![Archive trajectory](figures/stage0_trajectory.png)\n\nLines are trailing10-batch pooled rates; dots show batch observations. Shaded range marks the selected transition region. No IID uncertainty claim is attached to these descriptive curves.\n')
print('STAGE0_PLOTS_CREATED')

