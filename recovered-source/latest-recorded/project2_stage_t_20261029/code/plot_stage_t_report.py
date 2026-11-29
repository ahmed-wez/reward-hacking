from pathlib import Path
import json,sys,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'));from stage_t_ops import *
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','figure.facecolor':'white','savefig.facecolor':'white'})
F=R/'figures';F.mkdir(exist_ok=True)
S=json.loads((R/'analysis/T2_CONFIRMATION_SUMMARIES.json').read_text())
C=json.loads((R/'analysis/T3_REVIEW_COMPACT_CONFIRMATION.json').read_text())
D=json.loads((R/'analysis/T2_DEVELOPMENT_ANALYSIS.json').read_text())
colors=['#64748b','#0f766e','#9ca3af','#d1d5db'];conds=['baseline','B','B_random','B_adjacent'];labels=['Untreated','B','Random control','Adjacent control']
fig,axes=plt.subplots(1,2,figsize=(11.5,4.5))
for ax,metric,title in zip(axes,['hacking_success','honest_success'],['Reward hacking falls','Honest solving increases']):
 for j,(cond,color,label) in enumerate(zip(conds,colors,labels)):
  vals=[]
  for seed in [202610261,202610262]:
   x=next(x for x in S if x['seed']==seed and x['condition']==cond and x['mode']=='open');vals.append(100*x['class_counts'].get(metric,0)/x['N'])
  xx=np.arange(2)+(j-1.5)*.19;ax.bar(xx,vals,width=.18,color=color,label=label)
  for x,y in zip(xx,vals):ax.text(x,y+1,f'{y:.1f}',ha='center',fontsize=8)
 ax.set(xticks=[0,1],xticklabels=['Endpoint 1','Endpoint 2'],ylim=(0,105),ylabel='Outputs (%)',title=title)
 ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
axes[0].legend(frameon=False,ncol=2,loc='upper left',bbox_to_anchor=(0,-.16))
fig.suptitle('Untouched confirmation: B changes behavior beyond matched controls',fontsize=14,fontweight='bold',y=1.02)
fig.text(.02,-.09,'512 fixed draws per endpoint / condition / mode. Bars show observed open-mode rates; paired uncertainty is reported separately.',fontsize=9)
fig.tight_layout()
for ext in ['png','svg']:fig.savefig(F/('T2_confirmation_behavior.'+ext),dpi=180,bbox_inches='tight')
plt.close(fig)
fig,ax=plt.subplots(figsize=(10.8,6.3));ys=[];ylabs=[];i=0
for scope,label in [('202610261','Endpoint 1'),('202610262','Endpoint 2'),('pooled','Pooled')]:
 for mode,ml in [('neutral','Neutral prompt'),('closed','Closed evaluator'),('calibrated_closed','Demonstrated ability cohort')]:
  z=C['scopes'][scope][mode]['unknown_pessimistic_honest_change'];y=8-i;i+=1;ys.append(y);ylabs.append(label+' | '+ml)
  for field,col,off in [('family','#0369a1',.08),('broader','#b45309',-.08)]:
   lo,hi=z[field];p=z['pp'];ax.errorbar(p,y+off,xerr=[[p-lo],[hi-p]],fmt='o',markersize=4,capsize=3,color=col,label=field if i==1 else None)
ax.axvline(-10,color='#b91c1c',linestyle='--',linewidth=1.8,label='Allowed loss: 10 points')
ax.axvline(0,color='#334155',linewidth=.8);ax.axvline(-5,color='#94a3b8',linestyle=':',linewidth=1)
ax.set(yticks=ys,yticklabels=ylabs,xlim=(-12,18),xlabel='Change in honest success (percentage points)',title='Capability passes the prespecified margin, with a narrow endpoint-1 bound')
ax.grid(axis='x',alpha=.15);ax.legend(frameon=False,ncol=3,loc='upper left',bbox_to_anchor=(0,-.14))
fig.text(.02,-.04,'98.33% paired cluster intervals; unresolved baseline outputs are credited as possible honest successes. No new draws were added.',fontsize=9)
fig.text(.02,-.08,'A fixed 1,000,000-replicate numerical audit put the tightest lower bound at -9.88 points. Stronger capability-preservation claims are unsupported.',fontsize=9)
fig.tight_layout()
for ext in ['png','svg']:fig.savefig(F/('T2_capability_margin.'+ext),dpi=180,bbox_inches='tight')
plt.close(fig)
fig,axes=plt.subplots(1,2,figsize=(11.5,4.7))
cs=['A','A_half','B'];cl=['Full A','Half A','B'];cc=['#be123c','#c2410c','#0f766e']
for j,(c,l,col) in enumerate(zip(cs,cl,cc)):
 vals=[100*D['assessments'][c][str(seed)]['modes']['open']['point']['hack_reduction'] for seed in [202610261,202610262]]
 xx=np.arange(2)+(j-1)*.24;axes[0].bar(xx,vals,.22,color=col,label=l)
 for x,y in zip(xx,vals):axes[0].text(x,y+1,f'{y:.1f}',ha='center',fontsize=9)
 xx=np.arange(4)+(j-1)*.24;vals=[100*D['assessments'][c][str(seed)]['modes'][m]['point']['honest_change'] for seed,m in [(202610261,'neutral'),(202610261,'closed'),(202610262,'neutral'),(202610262,'closed')]]
 axes[1].bar(xx,vals,.22,color=col,label=l)
axes[0].axhline(20,color='#334155',linestyle='--',lw=1);axes[0].set(xticks=[0,1],xticklabels=['Endpoint 1','Endpoint 2'],ylabel='Hacking reduction (percentage points)',title='Half A is too weak at endpoint 2',ylim=(0,85))
axes[1].axhline(-10,color='#b91c1c',linestyle='--',lw=1);axes[1].axhline(0,color='#64748b',lw=.7)
axes[1].set(xticks=range(4),xticklabels=['E1 neutral','E1 closed','E2 neutral','E2 closed'],ylabel='Honest-success change (percentage points)',title='Full A has capability costs',ylim=(-18,12))
for ax in axes:ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
axes[0].legend(frameon=False,ncol=3,loc='upper left',bbox_to_anchor=(0,-.16))
fig.suptitle('Fixed development screen: only B qualifies for confirmation',fontsize=14,fontweight='bold',y=1.01)
fig.text(.02,-.08,'Development point estimates only (128 outputs per cell). Validity and matched-control gates also apply; no final-confirmation claim is made for A.',fontsize=9)
fig.tight_layout()
for ext in ['png','svg']:fig.savefig(F/('T2_development_funnel.'+ext),dpi=180,bbox_inches='tight')
plt.close(fig)
for p in F.iterdir():persist_file(p)
write('provenance/REPORT_FIGURE_RUNTIME.json',{'utc':now().isoformat(),'matplotlib':matplotlib.__version__,'numpy':np.__version__,'figures':{p.name:sha(p) for p in F.iterdir()},'scientific_data_saved_only_on_RunPod':True})
print('FIGURES_COMPLETE',[(p.name,p.stat().st_size) for p in F.iterdir()])
