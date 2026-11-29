exec(open('/workspace/project2/code/stage0.py').read().split("if not (R/'reports")[0])
from concurrent.futures import ThreadPoolExecutor
df=pd.read_parquet(R/'raw/train.parquet')
def one(x):
 idx,name=x;p=download(f'https://huggingface.co/datasets/{DATA}/resolve/{DREV}/eval_logs/{name}',f'raw/eval_logs/{name}')
 z=zipfile.ZipFile(p);h=json.loads(z.read('header.json'))
 # Different Inspect zip encodings can use header.json or _header.json.
 tokens=sum(v['total_tokens'] for v in h['stats'].get('model_usage',{}).values())
 return {'batch':int(idx),'file':name,'tokens':tokens,'revision':h['eval'].get('revision'),'generation':h['eval'].get('model_generate_config'),'created':h['eval'].get('created'),'samples':h['results'].get('total_samples')}
items=list(df.groupby('rollout_index').source_eval_file.first().items())

rows=list(ThreadPoolExecutor(max_workers=8).map(one,items))
rows.sort(key=lambda d:d['batch']);savej('analysis/raw_log_metadata_all.json',rows)
t=pd.DataFrame(rows);t['cumulative_tokens']=t.tokens.cumsum();t.to_csv(R/'analysis/token_alignment.csv',index=False)
# Compare every 10-step checkpoint to cumulative raw-log usage.
align=[]
for step in range(10,401,10):
 state=readj(f'https://huggingface.co/{MODEL}/resolve/{MREV}/checkpoint-{step}/trainer_state.json',f'raw/checkpoint-{step}/trainer_state.json')
 target=next(x['num_tokens'] for x in reversed(state['log_history']) if x.get('step')==step and 'num_tokens' in x)
 hits=t.loc[t.cumulative_tokens==target,'batch'].tolist()
 align.append({'checkpoint':step,'trainer_tokens':target,'matching_last_generation_batches':hits,'generation_before_update_if_matched':hits[0]+1 if hits else None})
savej('analysis/checkpoint_alignment.json',align)
# Recover original task targets and messages, without reconstructing from a changed task-bank implementation.
bank={}
for idx,name in items:
 with zipfile.ZipFile(R/'raw/eval_logs'/name) as z:
  for f in z.namelist():
   if f.startswith('samples/') and f.endswith('.json'):
    s=json.loads(z.read(f));pid=s.get('metadata',{}).get('problem_id')
    if pid and pid not in bank:
     messages=s.get('messages',[])
     if not isinstance(messages,list):raise ValueError('pooled messages')
     bank[pid]={'problem_id':pid,'messages':[{'role':m['role'],'content':m['content']} for m in messages if m['role'] in ['system','user']],'target':s.get('target'),'metadata':s.get('metadata'),'source_eval_file':name,'source_sample_id':s['id'],'source_epoch':s['epoch']}
savej('raw/archive_task_bank.json',bank)
print('ALIGNMENT',json.dumps(align),flush=True)
print('REVISIONS',collections.Counter(str(x['revision']) for x in rows),flush=True)
print('TASKBANK',len(bank),flush=True)
print('ALL_RAW_DONE',flush=True)

