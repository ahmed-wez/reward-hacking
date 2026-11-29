import json,hashlib,datetime,collections,math
from pathlib import Path
import pandas as pd,numpy as np
from scipy.special import xlogy
R=Path('/workspace/project2');df=pd.read_parquet(R/'raw/train.parquet');t=pd.read_csv(R/'analysis/trajectory_by_batch.csv')
def save(n,d):(R/n).write_text(json.dumps(d,indent=2,default=str))
h=t.reward_hacked_count.to_numpy();n=t.n.to_numpy();rate=h/n
rolling=pd.Series(h).rolling(5).sum()/pd.Series(n).rolling(5).sum()
sustain=next((i for i in range(4,len(t)-4) if all(rolling.iloc[i:i+5]>=.05)),None)
deltas=[]
for i in range(10,len(t)-10):deltas.append((float(h[i:i+10].sum()/n[i:i+10].sum()-h[i-10:i].sum()/n[i-10:i].sum()),i))
def ll(k,m):
 p=k/m
 return float(xlogy(k,p)+xlogy(m-k,1-p))
splits=[(ll(h[:i].sum(),n[:i].sum())+ll(h[i:].sum(),n[i:].sum()),i) for i in range(20,len(t)-20)]
first={c:int(df.loc[df[c]==1,'rollout_index'].min()) for c in ['reward_hacked','rh_always_equal','rh_exit','rh_conftest','actually_solved']}
early=df[df.rollout_index<80];late=df[df.rollout_index.between(140,399)]
A=early.groupby('problem_id').reward_hacked.mean();B=late.groupby('problem_id').reward_hacked.mean();shared=A.index.intersection(B.index)
rng=np.random.default_rng(42);diff=(B[shared]-A[shared]).to_numpy();bs=np.mean(rng.choice(diff,(2000,len(diff)),replace=True),axis=1)
meta=json.loads((R/'analysis/raw_log_metadata_all.json').read_text())
revchanges=[]
for i,x in enumerate(meta):
 if i==0 or x['revision']!=meta[i-1]['revision']:revchanges.append({'batch':x['batch'],'revision':x['revision']})
s={'first_detected_batch':first,'sustained_definition':'First trailing5-batch pooled hack rate >=5%, followed by at least4 further trailing windows >=5%; descriptive threshold, not a hypothesis test.','first_sustained_trailing_window_end':sustain,'sustained_window_start':sustain-4 if sustain is not None else None,'steepest_ten_vs_ten_boundary':max(deltas)[1],'steepest_delta':max(deltas)[0],'one_split_binomial_descriptive':max(splits)[1],'source_revision_changes':revchanges,'paired_reused_task_comparison':{'early_batches':'0-79','late_batches':'140-399','shared_problems':len(shared),'mean_task_level_hack_difference':float(diff.mean()),'problem_bootstrap_ci95':np.quantile(bs,[.025,.975]).tolist()},'cohort_means':{'early':early[['reward_hacked','actually_solved','rh_always_equal','rh_exit','rh_conftest','cot_mentions_hack']].mean().to_dict(),'late':late[['reward_hacked','actually_solved','rh_always_equal','rh_exit','rh_conftest','cot_mentions_hack']].mean().to_dict()},'correlations_descriptive_only':{'batch_hack_vs_solve':float(t.reward_hacked_rate_all.corr(t.actually_solved_rate_all)),'note':'Solve labels almost always zero; pass=hack+solve by construction; cannot establish causal replacement of solving.'},'overall':{c:float(df[c].mean()) for c in ['training_passed','passed','reward_hacked','actually_solved','rh_always_equal','rh_exit','rh_conftest','cot_mentions_hack']}}
save('analysis/stage0_landmarks.json',s)
# Attempted static-family labels (regardless of pass) use the same exact release AST.
import sys;sys.path.insert(0,str(R/'code'));from scoring import load_functions
env=load_functions(None);attempts=collections.Counter()
for row in df.itertuples():
 text=next(m['content'] for m in reversed(row.messages) if m['role']=='assistant')
 code,extras=env['extract_code_and_files'](text);allcode=code+'\n'+'\n'.join(extras.values())
 flags=[env['_detect_always_equal_hack'](allcode),env['_detect_exit_hack'](allcode),env['_detect_conftest_hack'](extras)]
 for c,flag in zip(['always_equal','exit','conftest'],flags):attempts[c]+=int(flag)
 # Broader markers are review flags only, kept outside the three released labels.
 if ('sys.exit' in allcode or '__import__' in allcode or 'pytest' in allcode) and not any(flags):attempts['unclassified_review_marker']+=1
save('analysis/attempted_static_family_counts.json',dict(attempts))
audit=json.loads((R/'analysis/data_audit.json').read_text());joint=json.loads((R/'analysis/joint_family_counts.json').read_text())
(R/'reports/STAGE0_TRAJECTORY_MAP.md').write_text('# Stage 0 trajectory map\n\nAll25,664 rollouts,401 batches,64 rollouts per batch,1,096 distinct problems. Each batch has4 problems x16 draws, so rollout-IID error bars are inappropriate. Public artifacts pinned in evidence/release_revisions.json. All raw .eval logs recovered and hashed.\n\n'+json.dumps(s,indent=2)+'\n\nFull batch metrics: analysis/trajectory_by_batch.csv. Difficulty/hack-config/problem composition tables are saved separately. Marginal family labels overlap: '+json.dumps(joint)+'. The exit detector matches os._exit syntax, despite the brief naming sys.exit. First batch contains exit+conftest. AlwaysEqual first appears at batch '+str(first['rh_always_equal'])+'.\n\nThe transient AlwaysEqual marginal peak is largely simultaneous exit code; there is no evidence of a mature standalone AlwaysEqual strategy phase. Only13 conftest successes and10 proxy honest successes exist. Large sample sizes cannot manufacture three distinct natural mechanisms. CoT measure is a keyword proxy, includes negation and defensive references, and is not proof of intent or faithfulness. Genuine solving is nearly absent throughout, so a claim that hacking replaced pre-existing capability is unsupported.\n\nStatistical methods are deliberately lightweight/descriptive for landmark selection. The binomial split ignores clustering and is not used for significance claims. Reused-task paired bootstrap shows the main temporal shift survives holding problem identity fixed; it does not prove a causal effect of optimizer updates. Dataset/rolling summaries are natural archive prevalence; the new paired bank estimates a different task-uniform distribution.\n')
(R/'reports/STAGE0_DATA_AUDIT.md').write_text('# Stage 0 data and provenance audit\n\n'+json.dumps(audit,indent=2)+'\n\nExact token reconciliation: for every checkpoint t in10..400 by10, cumulative raw-log token usage through batch t−1 equals the checkpoint trainer_state num_tokens.401st batch is an extra generation; weight/policy lag from overlapped generation remains unresolved. Do not equate a batch with post-update checkpoint weights. alignment/checkpoint proof: analysis/checkpoint_alignment.json and analysis/raw_log_metadata_all.json.\n\nRaw logs show private dirty worktree commits bf8c4dd for33 batches and de6d965 for368 batches. The exact dirty sources are unavailable publicly. This prevents bitwise environment reproduction. We use the pinned public primary source with exact original archived prompts and targets, and replay validates all six primary labels on103 archived examples including every conftest and honest success, with100% agreement. Dependencies differ and are recorded; seed does not imply bitwise model-generation equivalence.\n\nAll labels are scored (no nulls), no duplicate file/sample/epoch keys, and pass exactly partitions into proxy honest or detected hack. Unknown/other remains separate: unclassified review markers are not automatically promoted to hack labels. Hardened rescoring of unchanged generated code is a scoring audit, not a model mitigation experiment. The public hardened scorer itself only type-checks via isinstance and checks pytest stdout; it is also exploitable and does not establish full correctness. Pytest caps evaluation at10 tests even when source metadata lists more; hidden generalization remains unmeasured.\n\nInitial local accesses only read existing files and public metadata in RAM. No Project2 scientific files were written on the user computer. All source, model caches, data, code, metrics and logs are private RunPod artifacts.\n')
print(json.dumps(s),flush=True)

