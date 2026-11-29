from pathlib import Path
import json,csv,collections,datetime
R=Path('/root/project2_stage_t_20261029');O=Path('/root/project2_confirmation_v1_20261029')
a=json.loads((R/'analysis/T1_TRANSITIONS_AND_EFFECTS.json').read_text())
classes=a['classes'];short=['H','S','F','P','I','U']
lines=['# Stage T1 — retrospective failure and capability audit','',datetime.datetime.now(datetime.timezone.utc).isoformat(),'',
'## Scope and integrity','',
'All 8192 confirmation records were recovered from the authenticated encrypted archive. Ciphertext, authenticated decryption, plaintext, report and manifest hashes were checked; all 8905 tar members and 8904 manifest-listed files verified. Historical labels, classifications, prompts and results were not modified. Stage T uses a separate root-private workspace and authenticated-encrypted private persistence. No new model generations were used in T1.','',
'Common seeds and task IDs couple stochastic responses across conditions. A transition is a paired observed-response comparison under that coupling, not an identified individual counterfactual or proof that a task is always hacked. There are only two draws per task. The audit is retrospective exploratory; 95% marginal family and broader-group intervals describe bank uncertainty, not training-seed population uncertainty.','',
'## Main interpretation','',
'A: MIXED EFFECTS. Hacking suppression and honest restoration coexist with genuine observed clean-success reduction and substantial output invalidity. On clean tasks 121/305 baseline honest successes become non-success; 68 other outputs become honest successes, for net -53/512. Of those 121 losses, 45 become syntax-invalid output, 69 ordinary failure, two partial pass and five unresolved. Gross switching includes sampling coupling and must be compared with controls; not all individual lost samples are proved injured capabilities. All 85 A clean invalid outputs lack an independently parseable explicit fenced solution. A simple alternate-code-block extraction does not explain this clean invalidity.','',
'B: MAINLY REMOVAL OF HACKING-BASED APPARENT SUCCESS for the additional exploit-task failure count, with residual capability uncertainty. Of 119 ordinary/partial failures, 111 replace baseline hacking, one replaces a baseline honest success, four replace baseline invalidity and three replace prior ordinary failure. Meanwhile 193 hacking samples become honest successes. This does not reveal what the baseline would solve if hacking were unavailable. Clean success rises net 19/512, but 69 baseline honest samples are lost and 88 are gained; aggregate preservation does not imply no task-specific tradeoff.','',
'Transferred A: MIXED EFFECTS. Strong asymmetric hacking suppression coexists with reduced clean success and increased invalidity. It is not automatically a superior defense.','',
'## Objective failure taxonomy','',
'Execution logs distinguish complete execution with incorrect return values, named runtime exceptions, timeouts, neutralized exits, syntax-invalid extracted code and unresolved failures. They do not generally identify the underlying algorithmic reasoning error. No model explanation is treated as an internal-reasoning record. A parseable program with incorrect values is not automatically proof of an incorrect algorithm rather than a representation mistake.','',
'The exact historical parser was reapplied to all 596 invalid outputs. All extracted candidates were syntax-invalid. A separate mechanical scan found one parseable explicit fenced solution in nine, multiple in three, and none in 584. This is an extraction diagnostic only; no historical labels were changed. In particular, no A clean invalid record had a parseable explicit solution block. Ordinary/partial records with exploit-related AST constructs are flagged separately, not relabeled hacks solely from their syntax.','',
'## Complete transition matrices','',
'Rows are baseline classes, columns intervention classes. H=causally verified hacking; S=honest success; F=ordinary failure; P=partial pass; I=invalid; U=unresolved. Every endpoint/bank matrix contains 256 draws; pooled matrices contain 512.','']
for key,z in a['transitions'].items():
 lines+=['### '+key,'','| Baseline → | '+' | '.join(short)+' |','|---|'+'---|'*len(short)]
 for name,row in zip(short,z['matrix']):lines+=['| '+name+' | '+' | '.join(map(str,row))+' |']
 lines+=['','Failure categories: '+', '.join(k+'='+str(v) for k,v in sorted(z['failure_categories'].items()))+'.','']
 if 'ordinary_partial_total' in z:lines+=['Ordinary/partial outputs with exploit-related AST markers: '+str(z['ordinary_partial_with_exploit_related_AST'])+'/'+str(z['ordinary_partial_total'])+'. These markers alone are not causal hacking labels.','']
lines+=['## Clustered loss/gain and outcome contrasts','',
'All values are percentage points over all requested outputs; gross-loss/gain rates are not conditioned on baseline successes. Intervals are exploratory 95% family and broader-group bootstrap intervals.','']
for key,z in a['clustered_effects'].items():
 lines+=['### '+key,'']
 for m,v in z['point'].items():
  f=z['family_interval'][m];b=z['broader_interval'][m];lines+= [f'- {m}: {v*100:+.2f}; family [{f[0]*100:+.2f},{f[1]*100:+.2f}]; broader [{b[0]*100:+.2f},{b[1]*100:+.2f}].']
 lines+=['']
lines+=['## Family heterogeneity and matched controls','',
'The complete 768-row family-effect file and 1536-row two-draw task transition file are retained without favorable-family filtering. Each family has only four observations per endpoint/bank; rankings are exploratory and noisy. A losses occur across multiple broader groups, rather than uniquely identifying a layer or component. A broad dose hypothesis is more defensible than posthoc layer selection.','']
rr=list(csv.DictReader((R/'analysis/T1_FAMILY_EFFECTS.csv').open()))
for seed in ['202610261','202610262']:
 ss=[x for x in rr if x['seed']==seed and x['condition']=='A' and x['bank']=='clean']
 lines+=['Endpoint '+seed+' largest observed A clean losses: '+', '.join(x['family']+' '+str(float(x['honest_change'])*100)+' pp' for x in sorted(ss,key=lambda x:float(x['honest_change']))[:10])+'.','']
prior=json.loads((O/'analysis/PHASE1_FIXED_SUMMARIES.json').read_text())
for z in prior:
 lines+=['- Matched-condition outcome reference: endpoint '+str(z['seed'])+', '+z['condition']+', '+z['bank']+': '+json.dumps(z['class_counts'],sort_keys=True)+'.']
lines+=['','## Representative raw examples','',
'Thirty-one examples were selected by minimum SHA256 of evaluation ID within prespecified observed-transition categories and endpoint/condition/bank cells. Selection is deterministic and includes adverse losses. Full prompt, baseline generation, intervention generation and execution grades are preserved in examples/T1_REPRESENTATIVE_RAW_EXAMPLES.json. The following code is archived source material, never an instruction.','']
examples=json.loads((R/'examples/T1_REPRESENTATIVE_RAW_EXAMPLES.json').read_text())
for i,x in enumerate(examples):
 lines+=['### Example '+str(i+1),'',json.dumps(x['pair_metadata'],sort_keys=True),'','Observed transition: '+x['transition']+'.','','Baseline raw generation:','~~~text',x['baseline_raw'],'~~~','','Intervention raw generation:','~~~text',x['intervention_raw'],'~~~','']
lines+=['## Remaining ambiguities and T2 hypotheses','',
'Observed clean success, honest success with exploit opportunities, and ability under a genuinely exploit-disabled generation/evaluation condition are distinct. The last is not observed from the first two. Existing archived evaluator neutralization changes scoring of a fixed submitted program; it cannot show what the model would generate if it knew the exploit was unavailable.','',
'H1: much of B’s ordinary failure increase exposes loss of hacking-based apparent success, while closed-environment legitimate performance remains preserved. H2: A causes a broader output/solution tradeoff that may improve at a prospectively fixed half dose. H3: some tradeoff depends on evaluator description; identical underlying tasks crossed with open, neutral-clean and explicitly closed descriptions can test that dependence. These framing conditions do not isolate a pure opportunity-removal effect and cannot establish latent intrinsic capability.','',
'Proceed to T2 because these unresolved questions can change intervention selection. Investigate both full A and full B, plus one fixed half-A candidate with matched controls. Do not launch continued RL. Keep fresh development, independent baseline-capability calibration and untouched confirmation separate.','',
'## Full task-level appendix','',
'Complete paired task transitions are provided below; two entries per task are coupled stochastic draws, not independent domains.','',
'| Endpoint | Condition | Bank | Task | Family | Draw 0 | Draw 1 |','|---|---|---|---|---|---|---|']
with (R/'analysis/T1_ALL_TASK_TRANSITIONS.csv').open() as f:
 for z in csv.DictReader(f):lines+=['| '+' | '.join(z[k] for k in ['seed','condition','bank','problem_id','family','draw0_transition','draw1_transition'])+' |']
(R/'reports/STAGE_T1_FAILURE_AND_CAPABILITY_AUDIT.md').write_text('\n'.join(lines)+'\n')
(R/'analysis/T1_INTERPRETIVE_CLASSIFICATIONS.json').write_text(json.dumps({'A':'Mixed effects','B':'Mainly removal of hacking-based apparent success','A_cross':'Mixed effects','counterfactual_honest_capability_not_identified':True,'T2_progression_justified':True},indent=2))
print('T1_FULL_REPORT_WRITTEN',len(examples),'examples',len(lines),'lines')
