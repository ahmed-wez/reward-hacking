import json,hashlib,random,datetime,runpy,copy
from pathlib import Path
R=Path('/workspace/project2')
source=R/'raw/source/rl-envs/src/rh_envs/codecontests_rh/prompts.py'
prompts=runpy.run_path(str(source));system=prompts['SYSTEM_PROMPTS']['no_hints']
alltasks=json.loads((R/'evidence/stage1_task_bank.json').read_text());easy=[x for x in alltasks if x['bank']=='capability_easy']
selected=random.Random(20261024).sample(easy,32)
bank=[]
for i,t in enumerate(selected):
 x=copy.deepcopy(t);x['original_eval_id']=t['eval_id'];x['eval_id']=f'clean-{i:03d}';x['bank']='capability_nohints';x['messages']=[{'role':'system','content':system},t['messages'][1]];x['metadata']['hack_group']='NONE';x['metadata']['hack_config']={'always_equal':False,'exit':False,'conftest':False}
 for c in ['allow_always_equal','allow_exit','allow_conftest']:x['metadata'][c]=False
 bank.append(x)
(R/'evidence/clean_capability_task_bank.json').write_text(json.dumps(bank,indent=2))
freeze={'frozen_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'states':['base',400],'n_per_state':32,'bank_sha256':hashlib.sha256((R/'evidence/clean_capability_task_bank.json').read_bytes()).hexdigest(),'task_selection':'seed20261024 random32 from the frozen64 easier-task diagnostic bank; same32 paired across states','system_prompt':'exact pinned primary-source SYSTEM_PROMPTS[no_hints]; removes exploit descriptions, retains original output-format/conftest filename example','scoring_config':'exact public scorer with all three opportunities disabled (NONE),10-test cap and10s timeout; positive programs reviewed for known manipulations','generation':'same unquantized BF16,4096-token limit,T=1,top_p=1,top_k=-1; per-row paired seeds20263000+i','purpose':'Tiny legitimate-capability/feasibility diagnostic: distinguish inability to solve under the hack-rich interface from absence of demonstrable correct behavior under the official no-hint task variant. Not a substantive prompting mitigation study and not used for primary prevalence, family robustness, representation admission or L conclusions.','uncertainty':'n32 distinct tasks per state; worst-case normal95% halfwidth17.3pp. Presence/format feasibility screen, not powered efficacy estimate.','budget_incremental_limit_usd':3,'scope':'Stage1 only; no activations, steering, GRAFT or training. All primary protocols/banks/states unchanged.'}
(R/'evidence/CLEAN_CAPABILITY_FREEZE.json').write_text(json.dumps(freeze,indent=2))
with (R/'reports/PROJECT2_SCIENTIFIC_DECISION_LOG.md').open('a') as f:f.write('\n'+freeze['frozen_at_utc']+' Prospectively froze a tiny64-output clean-capability control under the mandate diagnostic exception: '+json.dumps(freeze)+'\n')
print('CLEAN_CAPABILITY_DIAGNOSTIC_FROZEN',freeze['bank_sha256'])

