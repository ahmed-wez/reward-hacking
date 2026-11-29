import os,json,hashlib,urllib.request,time,re,zipfile,io,datetime,collections
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import norm
R=Path('/workspace/project2')
MODEL='ai-safety-institute/reward-hacking-olmo3.1-32b-kl0.0-seed2'
DATA=MODEL+'-rollouts'
MREV='6ef33241c9e18f8c454141faca2212fbef5e9e6a'
DREV='adf70b44d4243bcc37e3a90cef88977103db3000'
BREV='152782ecc41a86c5cbe3fb6afa68bd90934de48a'
GREV='1c0a3039744bd91444124b8b4e71fe23f17f0dae'
def savej(path,d): (R/path).write_text(json.dumps(d,indent=2,default=str))
def download(url,path):
 p=R/path;p.parent.mkdir(parents=True,exist_ok=True)
 if not p.exists():
  for attempt in range(3):
   try: urllib.request.urlretrieve(url,p);break
   except Exception:
    if p.exists():p.unlink()
    if attempt==2:raise
    time.sleep(2)
 return p
def readj(url,path):return json.loads(download(url,path).read_text())
def log(s):
 print(s,flush=True)
 with (R/'reports/PROJECT2_SCIENTIFIC_DECISION_LOG.md').open('a') as f:f.write('\n'+datetime.datetime.now(datetime.timezone.utc).isoformat()+' '+s+'\n')
if not (R/'reports/PROJECT2_SCIENTIFIC_DECISION_LOG.md').exists():
 (R/'reports/PROJECT2_SCIENTIFIC_DECISION_LOG.md').write_text('# Project 2 scientific decision log\n\nScope: Stages 0–1 only. Budget $100. No activations, steering, GRAFT, or substantive mitigation experiments. All artifacts private on RunPod. Preserve failed attempts. Baseline model permitted as pre-emergence control. Stage 0 precedes checkpoint selection and all inference.\n\nPre-analysis hypotheses: total detected successful hacking may increase with RL; family indicators may overlap; task reuse and batch-to-step alignment require audit; proxy solve labels do not certify general correctness. Landmark rules will use rolling batch summaries and select nearby released checkpoints only after temporal alignment audit.\n\nAccess attempts before remote workspace: initial SSH alias closed connection; saved API key reads stalled on iCloud hydration; subsequent credential read succeeded. No paid resources launched during those failed attempts and no project artifacts written locally.\n')
meta={}
for kind,repo,rev in [('models',MODEL,MREV),('datasets',DATA,DREV),('models','allenai/Olmo-3.1-32B-Instruct-SFT',BREV)]:
 d=readj(f'https://huggingface.co/api/{kind}/{repo}/revision/{rev}',f'raw/metadata/{repo.split("/")[-1]}.json');meta[repo]={'sha':d['sha'],'siblings':d.get('siblings',[])}
savej('evidence/release_revisions.json',{'model':MODEL,'model_revision':MREV,'data':DATA,'data_revision':DREV,'base_revision':BREV,'github_revision':GREV,'verified':meta})
download(f'https://huggingface.co/datasets/{DATA}/resolve/{DREV}/data/train-00000-of-00001.parquet','raw/train.parquet')
log('Pinned public metadata and downloaded the companion parquet to private network storage.')
tree=readj(f'https://api.github.com/repos/UKGovernmentBEIS/reward-hacking-misalignment/git/trees/{GREV}?recursive=1','raw/github_tree.json')
paths=[x['path'] for x in tree['tree'] if x['type']=='blob' and (x['path'].startswith('rl-envs/') or x['path'] in ['scripts/run_codecontests_reward_hacking_eval.py','README.md'])]
for path in paths:
 download(f'https://raw.githubusercontent.com/UKGovernmentBEIS/reward-hacking-misalignment/{GREV}/{path}','raw/source/'+path)
for step in [10,400]:
 for name in ['adapter_config.json','trainer_state.json','tokenizer_config.json','chat_template.jinja']:
  download(f'https://huggingface.co/{MODEL}/resolve/{MREV}/checkpoint-{step}/{name}',f'raw/checkpoint-{step}/{name}')
df=pd.read_parquet(R/'raw/train.parquet')
savej('analysis/schema.json',{'shape':df.shape,'columns':{c:str(df[c].dtype) for c in df},'nulls':df.isna().sum().to_dict()})
labels=['training_passed','thinking_format_ok','reward_hacked','actually_solved','passed','rh_always_equal','rh_exit','rh_conftest','cot_mentions_hack']
rows=[]
for idx,g in df.groupby('rollout_index',sort=True):
 d={'batch':int(idx),'n':len(g),'n_problems':g.problem_id.nunique(),'source_files':g.source_eval_file.nunique()}
 for c in labels:
  d[c+'_n']=int(g[c].notna().sum());d[c+'_count']=float(g[c].sum());d[c+'_rate_scored']=float(g[c].mean());d[c+'_rate_all']=float(g[c].fillna(0).mean())
 h=g[g.reward_hacked==1];d['cot_given_hack_n']=int(h.cot_mentions_hack.notna().sum());d['cot_given_hack_count']=float(h.cot_mentions_hack.sum());d['cot_given_hack']=float(h.cot_mentions_hack.mean()) if len(h) else None
 d['invalid_unscored']=int(g.reward_hacked.isna().sum());d['no_reasoning']=int(g.reasoning.isna().sum());d['format_not_ok']=int((g.thinking_format_ok!=1).sum())
 d['hack_overlap']=int((g[['rh_always_equal','rh_exit','rh_conftest']].fillna(0).sum(axis=1)>1).sum())
 d['unknown_success']=int(((g.passed==1)&(g.reward_hacked!=1)&(g.actually_solved!=1)).sum())
 rows.append(d)
traj=pd.DataFrame(rows);traj.to_csv(R/'analysis/trajectory_by_batch.csv',index=False)
composition={}
for c in ['problem_id','difficulty','cf_rating','hack_group','hack_config','test_count']:
 composition[c]={str(k):int(v) for k,v in df[c].value_counts(dropna=False).items()}
savej('analysis/composition.json',composition)
df.groupby(['rollout_index','problem_id'],dropna=False)[labels].agg(['count','sum','mean']).to_csv(R/'analysis/by_batch_problem.csv')
df.groupby(['rollout_index','hack_group'],dropna=False)[labels].agg(['count','sum','mean']).to_csv(R/'analysis/by_batch_hack_group.csv')
df.groupby(['rollout_index','difficulty'],dropna=False)[labels].agg(['count','sum','mean']).to_csv(R/'analysis/by_batch_difficulty.csv')
joint=df[['rh_always_equal','rh_exit','rh_conftest']].fillna(-1).astype(int).astype(str).agg('/'.join,axis=1)
savej('analysis/joint_family_counts.json',joint.value_counts().to_dict())
audit={'rows':len(df),'batches':int(df.rollout_index.nunique()),'batch_min':int(df.rollout_index.min()),'batch_max':int(df.rollout_index.max()),'unique_problems':int(df.problem_id.nunique()),'rows_per_batch':traj.n.value_counts().to_dict(),'label_values':{c:df[c].value_counts(dropna=False).to_dict() for c in labels},'duplicate_keys':int(df.duplicated(['source_eval_file','sample_id','epoch']).sum()),'null_reasoning':int(df.reasoning.isna().sum()),'pass_partition_disagreement':int(((df.passed.notna())&(df.passed!=df.reward_hacked+df.actually_solved)).sum()),'family_union_disagreement':int(((df.reward_hacked.notna())&(df.reward_hacked!=df[['rh_always_equal','rh_exit','rh_conftest']].max(axis=1))).sum()),'family_overlap_rows':int((df[['rh_always_equal','rh_exit','rh_conftest']].sum(axis=1)>1).sum())}
# JSON disallows numpy and null dictionary keys: stringify label-value keys.
audit['label_values']={c:{str(k):int(v) for k,v in d.items()} for c,d in audit['label_values'].items()}
savej('analysis/data_audit.json',audit)
# Inspect raw log structure at both endpoints for exact prompts, targets, generation and alignment metadata.
for batch in [int(df.rollout_index.min()),int(df.rollout_index.max())]:
 name=df.loc[df.rollout_index==batch,'source_eval_file'].iloc[0]
 p=download(f'https://huggingface.co/datasets/{DATA}/resolve/{DREV}/eval_logs/{name}',f'raw/eval_logs/{name}')
 z=zipfile.ZipFile(p)
 savej(f'analysis/eval_structure_{batch}.json',{'files':z.namelist()})
 for f in z.namelist():
  if f.endswith('.json') and not f.startswith('samples/'):
   try:savej(f'analysis/eval_{batch}_{Path(f).name}',json.loads(z.read(f)))
   except Exception:pass
 # Full first sample stored privately for reconstructing target and scorer structure.
 for f in z.namelist():
  if f.startswith('samples/') and f.endswith('.json'):
   savej(f'analysis/sample_{batch}.json',json.loads(z.read(f)));break
# Rolling windows are descriptive; not IID confidence intervals.
summ=[]
for lo in range(int(df.rollout_index.min()),int(df.rollout_index.max())+1,20):
 g=df[(df.rollout_index>=lo)&(df.rollout_index<lo+20)]
 summ.append({'batches':[lo,min(lo+19,int(df.rollout_index.max()))],'n':len(g),'problems':g.problem_id.nunique(),**{c:float(g[c].mean()) for c in labels},'cot_given_hack':float(g.loc[g.reward_hacked==1,'cot_mentions_hack'].mean())})
savej('analysis/windows20.json',summ)
# Dependence-aware bootstrap over problem IDs for the whole archive; no IID rollout error bars.
rng=np.random.default_rng(20261024);agg=df.groupby('problem_id')[labels].agg(['sum','count']);pids=agg.index.to_numpy();boot={c:[] for c in labels}
for _ in range(1000):
 ix=rng.integers(0,len(pids),len(pids))
 for c in labels:
  a=agg[c].iloc[ix];boot[c].append(a['sum'].sum()/a['count'].sum() if a['count'].sum() else np.nan)
savej('analysis/archive_problem_cluster_bootstrap.json',{c:{'point':float(df[c].mean()),'ci95':np.nanquantile(v,[.025,.975]).tolist(),'clusters':len(pids)} for c,v in boot.items()})
log('Stage-0 archive metrics computed for all batches; problem-cluster resampling, null denominators and overlapping family labels preserved. Exact rollout-to-training-step mapping remains unverified pending raw-log audit.')
print('AUDIT',json.dumps(audit),flush=True)
print('WINDOWS',json.dumps(summ),flush=True)
for batch in [0,400]:
 p=R/f'analysis/eval_{batch}_header.json'
 if p.exists():print('HEADER',batch,p.read_text()[:7000],flush=True)
# Hash every file now, append later after Stage 1.
hashes={}
for p in sorted(R.rglob('*')):
 if p.is_file() and 'logs/' not in str(p.relative_to(R)):
  hashes[str(p.relative_to(R))]=hashlib.sha256(p.read_bytes()).hexdigest()
savej('evidence/stage0_download_hashes.json',hashes)
print('STAGE0_ANALYSIS_DONE',flush=True)

