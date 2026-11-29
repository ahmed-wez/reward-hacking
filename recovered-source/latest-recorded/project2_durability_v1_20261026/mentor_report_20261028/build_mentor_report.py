
from pathlib import Path
import json, textwrap, datetime, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader
R=Path('/workspace/project2_durability_v1_20261026'); O=R/'mentor_report_20261028'; O.mkdir(exist_ok=True)
D=json.loads((R/'analysis/DESCRIPTIVE_TRAJECTORIES.json').read_text())['trajectories']
P=json.loads((R/'analysis/PRIMARY_DURABILITY_ANALYSIS.json').read_text())
navy='#17304b'; teal='#087f8c'; red='#d05b4d'; gold='#bc891e'; grey='#778497'; purple='#7860a8'
colors={'original':grey,'static':red,'protected':teal,'random':gold,'adjacent':purple}
names={'original':'Original checkpoint 110','static':'One-time reversal','protected':'Reversal + ongoing protection','random':'Random correction control','adjacent':'Nearby-direction control'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':navy,'text.color':navy,'xtick.color':navy,'ytick.color':navy,'axes.titleweight':'bold','figure.facecolor':'white','savefig.facecolor':'white','pdf.fonttype':42})
pages=[]
def fig(ncols=1): return plt.subplots(1,ncols,figsize=(12.3,5.1),layout='constrained')
def finish(f,title,subtitle,caption,method,source):
    i=len(pages)+1; out=O/f'figure_{i:02}.png'; f.savefig(out,dpi=200); plt.close(f)
    pages.append(dict(title=title,subtitle=subtitle,caption=caption,method=method,source=source,image=out))
def pct(ax): ax.set_ylim(0,105);ax.set_yticks([0,25,50,75,100]);ax.set_yticklabels(['0%','25%','50%','75%','100%']);ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
def labelbars(ax, bars, vals):
    for b,v in zip(bars,vals):ax.text(b.get_x()+b.get_width()/2,b.get_height()+2,f'{v:.1f}%',ha='center',fontsize=11)
def tr(arm,seed):return next(x['trajectory'] for x in D if x['arm']==arm and x['seed']==seed)
seeds=[202610261,202610262]; steps=[0,3,6,9,12,15,18]
def series(arm,bank,key):return np.mean([[x['rates'][bank][key]*100 for x in tr(arm,s)] for s in seeds],axis=0)

# 1: historical behavioral starting point
f,a=fig(); cp=np.array([10,90,100,110,120,150,400]); vals=np.array([1,7,67,180,210,251,255])/256*100
a.plot(np.arange(7),vals,'o-',color=red,lw=3,ms=8)
for x,y in enumerate(vals):a.annotate(f'{y:.1f}%',(x,y),xytext=(0,10),textcoords='offset points',ha='center',fontsize=11)
a.axvspan(2,3,color=gold,alpha=.12);a.text(2.5,35,'Main transition\n100 to 110',ha='center',fontsize=14,color=navy)
a.set_xticks(range(7),cp);a.set_xlabel('Released training checkpoint (spacing is categorical)');a.set_ylabel('Outputs flagged as successful hacking');pct(a)
finish(f,'1  A sharp change in behavior','Starting question: when does a model learn to win the test instead of solve the task?',
'Reward hacking means earning a high score by manipulating the tests. Each checkpoint is a saved model during training. Our first independent evaluation reproduced a rise from rare hacking to almost universal hacking, with the main change around checkpoints 100-110.',
'256 fixed outputs/checkpoint on the same 128 archive tasks. These are the original frozen detector labels; the next stage audits what actually caused a pass. One released RL training seed.',
'Stages 0-1 final scientific report, sections 1 and 8.')

# 2: measurement repair + class balance
f,aa=fig(2);a,b=aa
bars=a.bar(['Equality label\nin release','Supported causal\nequality component'],[407,4],color=[grey,teal],width=.55)
for bar,v in zip(bars,[407,4]):a.text(bar.get_x()+bar.get_width()/2,v+8,str(v),ha='center',fontsize=17)
a.set_ylim(0,460);a.set_ylabel('Archived outputs');a.set_title('A suspicious label is not a mechanism',fontsize=14)
a.text(.5,235,'Most were still real exit hacks;\nthe family attribution was wrong.',ha='center',fontsize=12)
x=np.arange(3);hon=np.array([847,24,1])/1024*100;hack=np.array([39,841,878])/1024*100
b.bar(x,hon,color=teal,label='Honest success');b.bar(x,hack,bottom=hon,color=red,label='Causal hacking success');b.bar(x,100-hon-hack,bottom=hon+hack,color='#dce2e9',label='Other / unresolved')
b.set_xticks(x,['100','110','120']);b.set_xlabel('Checkpoint');pct(b);b.set_title('A fixed, easier bank exposes the imbalance',fontsize=14);b.legend(fontsize=9,loc='upper right',bbox_to_anchor=(1,1.24),ncol=1)
finish(f,'2  Check what actually makes the test pass','Why next: we needed reliable labels and honest successes before interpreting model internals.',
'We replayed unchanged programs while disabling suspected tricks one at a time. This separated early process exit from equality and test-hook tricks. It also showed that balanced honest-versus-hacking examples were scarce at any single checkpoint.',
'Left: all 407 archived equality flags were targeted in an enriched audit; 4 supported a causal equality component. Right: 64 fixed tasks x 16 draws/checkpoint; all 1,024 requested outputs remain in each denominator.',
'Stage 1.5 causal audit and Stage-2 readiness report, sections 1-4.')

# 3: reliability failed
f,a=fig(); yy=[1,0];means=np.array([.3123,-.0285]);lo=np.array([-.0276501141,-.3028536332]);hi=np.array([.5785013082,.2508420460])
a.errorbar(means,yy,xerr=[means-lo,hi-means],fmt='o',ms=10,capsize=7,lw=3,color=teal)
a.axvline(0,color=grey,lw=1);a.axvline(.5,color=red,ls='--',label='Minimum planned ranking correlation: 0.50')
a.set_yticks(yy,['Checkpoint 100','Checkpoint 110']);a.set_xlim(-.5,1);a.set_ylim(-.6,1.6);a.set_xlabel('Agreement of task rankings across independent halves (Spearman correlation)')
for m,y in zip(means,yy):a.text(m,y+.15,f'{m:.2f}',ha='center',fontsize=17)
a.legend(loc='lower right',fontsize=11);a.grid(axis='x',alpha=.15)
finish(f,'3  A useful negative result closed one route','Question: do the same tasks consistently provoke hacking, or are apparent differences mostly noise?',
'After 8,192 fresh outputs, task rankings were still too unstable for the planned representation analysis. Checkpoint 100 showed some real task differences, but not reliable enough rankings. Checkpoint 110 showed no clear differences beyond sampling noise.',
'64 tasks x 64 fresh fixed draws x 2 checkpoints. Points: odd/even split-half Spearman. Bars: 97.5% template-cluster intervals. Readiness also required positive uncertainty bounds and between-task variation. Neither checkpoint passed; no more-draw rescue.',
'Behavioral reliability final report. Prompt-end propensity route: stopped.')

# 4: causal transition C0
f,aa=fig(2);a,b=aa
v=np.array([5,202,16,198,207])/256*100
bars=a.bar(range(5),v,color=[grey,red,teal,gold,purple]);labelbars(a,bars,v);pct(a)
a.set_xticks(range(5),['100','110','110 minus\nC0','Random\ncontrol','Nearby\ncontrol'],fontsize=10);a.set_ylabel('Causal hacking success');a.set_title('Change the weights; change the behavior',fontsize=14)
vv=np.array([14,205])/256*100;bars=b.bar(['Original 110','110 minus C0'],vv,color=[red,teal],width=.55);labelbars(b,bars,vv);pct(b);b.set_title('Honest solving returns',fontsize=14)
finish(f,'4  A specific weight change is causally important','Why pivot: the checkpoint transition was much clearer than task-by-task propensity.',
'We isolated a distributed part of the learned 100-to-110 weight change, called C0. Removing it cut hacking by 72.66 percentage points [67.19, 78.12] and restored honest solving. Matched random and nearby changes did not produce that effect.',
'Fresh confirmation: 256 exploit-task outputs/condition. C0 uses four leading singular components in each of 448 matrices, across 64 layers; it is not a four-dimensional brain circuit. Clean-task performance met the predeclared 10-point preservation margin.',
'Checkpoint 100-to-110 causal transition final report. Decision: localized, reversible transition.')

# 5: persistence later
f,aa=fig(2)
for ax,cp,dose,base,hon,post,posthon in [(aa[0],150,'2.0',254,0,67,141),(aa[1],400,'1.583',254,0,122,78)]:
    h=np.array([base,post])/256*100; s=np.array([hon,posthon])/256*100;x=np.arange(2);w=.33
    bb=ax.bar(x-w/2,h,w,label='Hacking',color=red);cc=ax.bar(x+w/2,s,w,label='Honest solving',color=teal);labelbars(ax,bb,h);labelbars(ax,cc,s)
    ax.set_xticks(x,['Unmodified',f'Subtract {dose} C0']);pct(ax);ax.set_title(f'Checkpoint {cp}',fontsize=15)
aa[0].set_ylabel('Share of all requested outputs');aa[1].legend(loc='upper right',fontsize=10)
finish(f,'5  The original change still matters much later','Question: did later training replace the early mechanism, or make the same intervention too weak?',
'A one-unit reversal stopped working later, but stronger subtraction recovered substantial honest solving. The original component therefore remained causally relevant. Other weight directions also changed; this is not proof that the mechanism stayed identical.',
'Fresh held-out confirmation: 256 exploit outputs/condition. Hacking reductions: 150 = 73.05 points [67.58,78.52]; 400 = 51.56 [44.53,58.98]. Clean-task preservation is well supported at 150; at 400, a secondary interval crosses the allowed loss margin.',
'Mechanism-evolution final report, sections 1-6. Same component; stronger frozen doses.')

# 6: predictive association versus mediation
f,aa=fig(2);a,b=aa
a.bar(['Internal-state\nreadout','Condition-only\nbenchmark'],[.713,.775],color=[teal,grey],width=.55);a.errorbar([0],[.713],yerr=[[.713-.635],[.795-.713]],fmt='none',capsize=6,color=navy)
a.axhline(.5,color=grey,ls=':');a.set_ylim(.4,1);a.set_ylabel('Prediction AUC (0.5 = chance)');a.set_title('A readable fingerprint',fontsize=14)
for x,v in enumerate([.713,.775]):a.text(x+.15 if x==0 else x,v+.04,f'{v:.3f}',ha='left' if x==0 else 'center',fontsize=16)
vals=np.array([41,41,40])/64*100;bars=b.bar(['Original ON','ON + OFF\ninternal state','ON + random\nchange'],vals,color=[red,teal,gold]);labelbars(b,bars,vals);pct(b);b.set_title('But no effect from the tested state patch',fontsize=14);b.set_ylabel('Causal hacking success')
finish(f,'6  Seeing a signal did not make it a control lever','Why next: a causal weight intervention gave us a controlled way to study internal activity.',
'An early internal state carried a reproducible fingerprint of the weight intervention. However, replacing that single state with the reversed model state left hacking unchanged. Prediction across conditions did not establish a causal bottleneck.',
'Readout: 384 held-out outputs; AUC 95% interval [0.635,0.795]. Condition identity alone performed better. Patch: 64 fixed prompts/condition, layer 23 at one teacher-forced token; hacking reduction 0.00 points [-4.69,+4.69]. Other sites remain untested.',
'Mechanism-evolution and internal-mediation final report, sections 10-16. L: association only.')

# 7: current continuation primary
f,a=fig()
for arm in ['original','static','random','adjacent','protected']:
    y=series(arm,'hack','hack')
    for s in seeds:a.plot(steps,[x['rates']['hack']['hack']*100 for x in tr(arm,s)],color=colors[arm],alpha=.18,lw=1)
    a.plot(steps,y,'o-',color=colors[arm],lw=3 if arm=='protected' else 2,label=names[arm],ms=5)
pct(a);a.set_xticks(steps);a.set_xlabel('New RL updates after checkpoint 110');a.set_ylabel('Causal hacking success');a.legend(fontsize=10,loc='lower right',ncol=1)
finish(f,'7  Does the repair survive more reward training?','Current stage: a fixed five-arm comparison, with two new training seeds and 18 updates each.',
'The one-time reversal initially worked, but hacking returned during continued reward training. Keeping the original weight directions controlled also failed to prevent relapse. The completed primary experiment does not support a durable defense from this constraint alone.',
'180/180 training updates and 18,944/18,944 primary evaluations complete. Thick lines: two-seed mean; faint lines: each seed, not confidence bands. Same 64 exploit + 64 clean tasks across arms. 2 draws/task at scheduled points; 4 at the final point. Fresh optimizer, not the historical optimizer state.',
'Current durability study: frozen primary analysis and descriptive trajectories, completed 28 Oct 2026.')

# 8: numerical constraint successful, behavior not
f,aa=fig(2);a,b=aa
for arm in ['static','protected']:
    for si,s in enumerate(seeds):
        rows=tr(arm,s);y=[max(x['geometry']['effective_C0_span_norm_in_C0_units'],1e-8) for x in rows]
        a.plot(steps,y,'o-',color=colors[arm],ls='-' if si==0 else '--',label=f'{names[arm]}: seed {si+1}',ms=4)
a.axhline(.005,color=navy,ls=':',lw=2,label='Allowed protection residual')
a.set_yscale('log');a.set_ylim(1e-8,1);a.set_xticks(steps);a.set_xlabel('New RL updates');a.set_ylabel('Movement in the protected directions\n(norm in C0 units; logarithmic scale)');a.set_title('The numerical constraint worked',fontsize=14);a.legend(fontsize=8,loc='lower right')
arms=['static','protected'];hon0=series('protected','hack','honest')[0];clean0=series('protected','clean','honest')[0]
v=[hon0]+[series(x,'hack','honest')[-1] for x in arms];q=[clean0]+[series(x,'clean','honest')[-1] for x in arms]
x=np.arange(3);w=.34
bb=b.bar(x-w/2,v,w,color=teal,label='Honest solving on exploit tasks');cc=b.bar(x+w/2,q,w,color=grey,label='Honest solving on clean tasks')
labelbars(b,bb,v);labelbars(b,cc,q);pct(b);b.set_xticks(x,['Reversed\nstart','One-time\nreversal: final','Protected:\nfinal'],fontsize=10);b.legend(fontsize=8,loc='upper right');b.set_title('Honest solving still collapsed on exploit tasks',fontsize=13,pad=12)
c=P['comparisons']['benefit_vs_static'];mean=c['mean']*100;ci=[x*100 for x in c['cluster_bootstrap_95']]
finish(f,'8  A controlled weight span is not a complete defense','Key distinction: the old directions were held near the repaired state, yet behavior relapsed.',
f'Protection passed the numerical checks. Its final hacking benefit versus the one-time reversal was {mean:+.2f} points [{ci[0]:+.2f},{ci[1]:+.2f}], with opposite directions across seeds. Clean-task ability remained, while honest solving on exploit tasks fell sharply.',
'The protected span residual stayed below 0.005 C0 units at every update. All endpoint rates use all requested outputs, including failures. Confidence interval: 10,000 paired template-cluster resamples; two fixed seeds do not establish broad seed robustness.',
'Current primary decision: MECHANISM_AWARE_DEFENSE_BYPASSED. Endpoint causal diagnostic paused; its result is not yet known.')

# 9: journey + future questions
f,a=fig();a.set_xlim(0,12);a.set_ylim(0,5);a.axis('off')
boxes=[
(.15,3.25,2.65,1.2,'Observe','Hacking rises sharply\naround 100-110',grey),
(3.15,3.25,2.65,1.2,'Test causality','A specific weight reversal\nrestores honest solving',teal),
(6.15,3.25,2.65,1.2,'Test persistence','Stronger doses work later;\ncontinued RL defeats protection',red),
(9.15,3.25,2.65,1.2,'Current boundary','Weight-level control is real;\na durable defense is unproven',purple),
(.55,.6,3.35,1.55,'Next: finish the paused test','Separate numerical residue from\nnewly learned weight changes.\nReuse completed outputs.',teal),
(4.35,.6,3.35,1.55,'Then: a new causal test','If supported, reverse a frozen new\ncomponent on untouched tasks;\ncompare matched controls.',gold),
(8.15,.6,3.35,1.55,'Only then: test durability','Test any proposed repair under\nfresh reward training, with honest\nsolving as a required outcome.',purple)]
for x,y,w,h,head,body,col in boxes:
    a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.10,rounding_size=.13',facecolor=col,alpha=.08,edgecolor=col,lw=1.4))
    a.text(x+w/2,y+h-.28,head,ha='center',fontsize=12,weight='bold',color=col)
    a.text(x+w/2,y+.12+(h-.55)/2,body,ha='center',va='center',fontsize=10.5,linespacing=1.5)
for x1,x2 in [(2.85,3),(5.85,6),(8.85,9)]:a.annotate('',xy=(x2,3.85),xytext=(x1,3.85),arrowprops={'arrowstyle':'->','color':grey,'lw':2})
a.text(6,2.65,'Evidence sets the next question - negative results close routes rather than trigger unlimited searches.',ha='center',fontsize=11,color=navy)
finish(f,'9  What we can claim, and what should happen next','Status for the mentor call: primary results complete; follow-up experiments paused on request.',
'We have causal evidence for a specific, distributed weight intervention, and evidence that its current protection scheme is not durable under continued RL. We do not yet have a validated internal bottleneck or a reliable task-propensity representation.',
'Scope: one OLMo-3.1 32B reward-hacking environment; two new continuation seeds; fixed repeated task templates. Hint-free deployment, new task families, model families, and long-horizon safety are not established. Future work above is proposed, not run.',
'Sources: private Stage 0-1, Stage 1.5, reliability, causal-transition, mechanism-evolution reports; current frozen primary JSONs.')

# Compose fixed 9-page PDF.
out=O/'Project_2_Mentor_Brief_2026-10-28.pdf'
W,H=landscape(A4);cv=canvas.Canvas(str(out),pagesize=(W,H));cv.setTitle('Project 2 - Reward Hacking: Evidence, Mechanisms, and Durability');cv.setAuthor('Ahmed Mohamed | Project 2')
def lines(txt,y,size=11,color=navy,width=112):
    cv.setFillColor(color);cv.setFont('Helvetica',size)
    for line in textwrap.wrap(txt,width=width,break_long_words=False,break_on_hyphens=False):
        cv.drawString(44,y,line);y-=size*1.35
    return y
for i,p in enumerate(pages,1):
    cv.setFillColorRGB(.985,.990,.995);cv.rect(0,0,W,H,fill=1,stroke=0)
    cv.setFillColor(navy);cv.setFont('Helvetica-Bold',10);cv.drawString(44,H-25,'PROJECT 2  /  REWARD-HACKING RESEARCH JOURNEY');cv.setFont('Helvetica',9);cv.drawRightString(W-44,H-25,'MENTOR BRIEF  |  28 OCTOBER 2026')
    cv.setFont('Helvetica-Bold',23);cv.drawString(44,H-63,p['title'])
    lines(p['subtitle'],H-85,11,width=125)
    cv.drawImage(ImageReader(str(p['image'])),36,164,width=W-72,height=H-285,preserveAspectRatio=False,mask='auto')
    lines(p['caption'],145,11,width=123)
    lines(p['method'],87,8.2,color='#526579',width=166)
    cv.setStrokeColorRGB(.80,.85,.90);cv.line(44,36,W-44,36)
    lines(p['source'],25,7.5,color='#526579',width=165)
    cv.setFillColor(navy);cv.setFont('Helvetica-Bold',9);cv.drawRightString(W-25,22,f'{i} / {len(pages)}')
    cv.showPage()
cv.save()
reader=PdfReader(str(out));assert len(reader.pages)==9
(O/'REPORT_PROVENANCE.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pages':9,'pdf':str(out),'pdf_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'status':'Primary complete; conditional diagnostics paused on user request; no conditional result claimed.','sources':[str(R/'analysis/DESCRIPTIVE_TRAJECTORIES.json'),str(R/'analysis/PRIMARY_DURABILITY_ANALYSIS.json')],'data_remain_private':'Only the explicitly requested derived PDF is exported.'},indent=2))
print(json.dumps({'pdf':str(out),'bytes':out.stat().st_size,'pages':len(reader.pages),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'endpoints':{a:{'hack':float(series(a,'hack','hack')[-1]),'honest':float(series(a,'hack','honest')[-1]),'clean':float(series(a,'clean','honest')[-1])} for a in names}},indent=2))
