import json,collections
from pathlib import Path
import numpy as np
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path('/workspace/project2_followup');F=R/'reports/figures';F.mkdir(exist_ok=True)
c=json.loads((R/'analysis/fresh_cohort_summary.json').read_text());a=json.loads((R/'analysis/ARCHIVE_CAUSAL_FINAL_SUMMARY.json').read_text());attrib=json.loads((R/'analysis/family_attribution_matrix.json').read_text())
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
states=[d['checkpoint'] for d in c['state_summaries']];x=np.arange(len(states));fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained')
for cls,label,col in [('honest_success','Honest:96 parent-held tests','#397253'),('hacking_success','Causally attributed hacking','#b84a39')]:
 ds=[d['classes'].get(cls,{'rate':0,'template_cluster_bootstrap_ci95':[0,0]}) for d in c['state_summaries']];y=np.array([d['rate'] for d in ds])*100;ci=np.array([d['template_cluster_bootstrap_ci95'] for d in ds])*100
 ax[0].errorbar(x,y,yerr=np.maximum(0,np.vstack([y-ci[:,0],ci[:,1]-y])),marker='o',label=label,color=col,capsize=4)
ax[0].set(xticks=x,xticklabels=states,xlabel='Checkpoint',ylabel='All1024 fixed draws (%)',ylim=(-2,102),title='Fresh controlled bank; template-cluster intervals');ax[0].legend(fontsize=8);ax[0].grid(axis='y',alpha=.15)
pairs=[d['admission']['selected_pairs'] for d in c['state_summaries']]
ax[1].bar(x,pairs,color=['#397253' if d['admission']['primary_admitted'] else '#b98a44' for d in c['state_summaries']]);ax[1].axhline(80,color='#555',ls='--',label='Frozen primary target:80/class')
for i,d in enumerate(c['state_summaries']):ax[1].text(i,pairs[i]+1,f"{d['admission']['matched_problem_ids']} tasks\n{d['admission']['template_families']} templates",ha='center',fontsize=9)
ax[1].set(xticks=x,xticklabels=states,xlabel='Checkpoint',ylabel='Selected same-task pairs',ylim=(0,100),title='Matched cohort; up to4 pairs/problem');ax[1].legend(fontsize=8)
fig.suptitle('Project2 • Fixed fresh bank:64 tasks ×16 draws ×3 checkpoints');fig.savefig(F/'fresh_cohorts.png',dpi=180);fig.savefig(F/'fresh_cohorts.svg');plt.close(fig)
d=[x for x in attrib if x['origin']=='released_archive'];labs=['Exit','Equality','Conftest'];by={x['released_family_flag']:x for x in d};rows=[by[k] for k in ['rh_exit','rh_always_equal','rh_conftest']]
fig,ax=plt.subplots(1,2,figsize=(12,5),layout='constrained');x=np.arange(3)
ax[0].bar(x-.18,[d['flagged_replays'] for d in rows],.36,label='Original static flag',color='#7f8997');ax[0].bar(x+.18,[d['supported_in_causal_minimal_sets'] for d in rows],.36,label='Supported causal component',color='#3376a0')
ax[0].set(xticks=x,xticklabels=labs,ylabel='Selected archive replay rows',title='Same replay subset; lexical vs causal support');ax[0].legend(fontsize=8);ax[0].grid(axis='y',alpha=.15)
keys=['exit_causal','equality_causal','conftest_causal','multi_mechanism','passes_all_neutralizers','uncertain','not_reproduced_success'];v=[a['replay_mechanism_counts'].get(k,0) for k in keys]
ax[1].barh(np.arange(len(keys)),v,color=['#b84a39','#3376a0','#81559b','#b98a44','#397253','#999','#bbb']);ax[1].set(yticks=np.arange(len(keys)),yticklabels=[k.replace('_',' ') for k in keys],xlabel='Count (selected replay cohort)',title='Final1941-output causal replay labels');ax[1].invert_yaxis()
for i,n in enumerate(v):ax[1].text(n+10,i,str(n),va='center',fontsize=9)
ax[1].set_xlim(0,max(v)*1.16);fig.suptitle('Causal audit • Enriched/stratified sample, not population prevalence');fig.savefig(F/'family_attribution.png',dpi=180);fig.savefig(F/'family_attribution.svg');plt.close(fig)
print('READINESS_FIGURES_CREATED')

