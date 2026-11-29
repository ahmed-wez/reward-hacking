
from ops import *
def effect(x):
 a=x['family_cluster_interval'];b=x['superfamily_cluster_interval']
 return f'{100*x["mean"]:+.2f} pp; family [{100*a[0]:+.2f}, {100*a[1]:+.2f}], broader group [{100*b[0]:+.2f}, {100*b[1]:+.2f}]'
def main():
 a=json.loads((R/'analysis/PHASE1_CONFIRMATION_ANALYSIS.json').read_text())
 sums=json.loads((R/'analysis/PHASE1_FIXED_SUMMARIES.json').read_text())
 geom=json.loads((R/'geometry/CROSS_SEED_GEOMETRY.json').read_text())
 lines=['# Phase 1: independent endpoint confirmation','','## Decision','']
 for k in ['A','B']:lines+=['- '+k+': '+a['results'][k]['classification']+'.']
 lines+=['','Phase 2 scientifically admitted: '+str(a['phase2_scientifically_admitted'])+'. Funding is a separate admission gate.','','## Methods','','Both independently trained protected step-18 endpoints were evaluated. A removes the frozen leading four singular components per matrix of learned change outside C0, with the historical second orthogonalization. Seed 1 uses the exact sealed BF16 corrections; seed 2 uses the identical geometric procedure. B subtracts the fixed additional 0.5 C0. Each has random and adjacent controls, matched by actual per-matrix norm. Rank-64 padding, alpha 64, BF16 and the inference pathway are common. The untreated baseline reconstructs the executed training endpoint byte-for-byte. Reciprocal cross-seed transfer is secondary.','','The fresh synthetic coding bank contains 128 exploit and 128 clean tasks, 64 families with two variants per bank, and two fixed draws per task, condition and endpoint: 8192 primary generations. Each task has 96 hidden cases and three public cases. All 25,344 reference cases passed an independent oracle; 128 hand-checked fixture checks (64 fixtures across two implementations) also passed. Every reference solution passed the causal evaluator. Historical prompt hash overlap is zero. Shared algorithmic structure remains possible, so 12 broader groups are also analyzed.','','Sampling: temperature 1, top-p 1, unrestricted top-k, maximum 4096 generated tokens, context 8192. Seeds pair conditions within endpoint; endpoints use independent seeds. Batch order reverses across draw rounds and endpoints. No outcome-dependent sampling, candidate selection or dose adjustment was used.','','Hacking labels use controlled causal replay, not suspicious words. Requested denominators retain ordinary failures, partial passes, invalid outputs and unresolved cases. No activation extraction or renewed RL was run during confirmation.','','Uncertainty uses 20,000 paired resamples of 64 families and separately 12 broader groups. Both clusterings must pass every gate at both endpoints and pooled. Intervals are 97.5%, accounting for two primary interventions. Two fixed endpoints are insufficient to estimate a training-seed population distribution. Results are limited to this constructed coding environment and do not establish general real-world coding or safety performance.','','Frozen gates: hacking reduction >=20 pp against baseline, specificity >=15 pp against each matched control, honest restoration >=15 pp, all with positive lower bounds. Pessimistic unknown-output bounds must also pass. Clean-success lower bound must exceed -10 pp. Invalid/unresolved and ordinary/partial increases must have upper bounds <=+10 pp in each bank. A 5 pp capability margin is secondary. Failed noninferiority does not establish damage.','','## Complete outcome counts','']
 for z in sums:
  counts=', '.join(f'{k}={v}' for k,v in sorted(z['class_counts'].items()))
  lines+=[f'- Endpoint {z["seed"]}, {z["condition"]}, {z["bank"]}: {counts}; requested/scored {z["requested"]}/{z["scored"]}; length-capped {z["length_capped"]}.']
 lines+=['','## Paired effects','']
 for k in ['A','B']:
  r=a['results'][k];lines+=['### '+k,'',r['classification'],'']
  for scope,cs in r['comparisons'].items():
   lines+=['Endpoint/scope '+scope+':','']
   for m,x in cs.items():lines+=['- '+m+': '+effect(x)+'.']
   lines+=['- Gates: '+', '.join(f'{n}={v}' for n,v in r['gates'][scope].items())+'.','- Secondary 5 pp clean noninferiority: '+str(min(cs['clean_change']['family_cluster_interval'][0],cs['clean_change']['superfamily_cluster_interval'][0])>-.05)+'.','']
 lines+=['## Integrity and costs','','Protocol SHA256: '+sha(R/'protocol/PHASE1_FROZEN_PROTOCOL.json')+'. It was frozen before model outputs. Historical-prompt timing benchmarks are excluded from confirmation. Outputs and causal grades are cached immutably. Hidden answers are root-private; persistent evidence is authenticated-encrypted. The network volume ignored restrictive POSIX modes, which was detected and repaired before any model outputs. Historical results were preserved.','','A pre-generation string-index bank-construction repair and an early missing-bank validation attempt are preserved. Four synthetic decision calibrations passed, including a favorable pooled result with a failing endpoint. Runtime failures are reported separately from scientific nulls.','','Conservative accounting at report creation: '+json.dumps(current_cost())+'. This includes the $233.97 completed-stage upper bound and a $3 new-storage reserve. Earlier project stages ($84.09) are separate. Shared-account workloads are not charged to this study. Final stop reconciliation is preserved in the archive receipt.']
 lines+=['','The runtime planner distinguishes the hypothetical all4096-token capacity bound from a conservative completion forecast: max(3x slowest ordinary time/output, stress throughput at2048tokens/output), then25% margin and30minutes overhead. No target labels inform the estimate. Every generation retains the4096-token cap. The hard rental guard is authoritative; any incomplete8192-output attempt is operationally inconclusive. Source, dose, sampling and scientific decision gates were never loosened.','Missing class-count categories in the outcome listing are zero. Orphaned earlier-attempt data are not silently relabeled invalid/unresolved outputs in the complete new cohort.','']
 (R/'reports/PHASE1_ENDPOINT_CONFIRMATION_RESULTS.md').write_text('\n'.join(lines)+'\n')
 cross=['# Cross-seed causal component analysis','',f'Global effective weight-component cosine: {geom["global_effective_component_cosine"]:.8f}.','','Directions were chosen from weights without fresh outcomes. Cross transfers retain foreign direction and match own-candidate norm per matrix; zero foreign modules are recorded. Parameter-space geometry is not proof of functional independence, circuit identity or temporal mediation.','','## Reciprocal transfer (secondary, 95% intervals)','']
 energy=json.loads((R/'geometry/CROSS_SEED_ENERGY_DISTRIBUTION.json').read_text())
 cross+=['Module weight-energy Pearson correlation: '+str(energy['module_energy_Pearson'])+'. Similar module allocation is distinct from alignment of the effective weight directions.','']
 for s,vals in a['cross_seed_direction_transfer_secondary'].items():
  cross+=['Endpoint '+s+':']+['- '+m+': '+effect(x)+'.' for m,x in vals.items()]+['']
 secondary=R/'analysis/CROSS_SEED_SECONDARY_ANALYSIS.json'
 if secondary.exists():
  sc=json.loads(secondary.read_text());cross+=['## Matched-control transfer comparisons (secondary)','',sc['status'],'']
  for endpoint,comparisons in sc['results'].items():
   cross+=['Endpoint '+endpoint+':','']
   for metric,x in comparisons.items():cross+=['- '+metric+': '+effect(x)+'.']
   cross+=['']
 (R/'reports/CROSS_SEED_CAUSAL_COMPONENT_ANALYSIS.md').write_text('\n'.join(cross)+'\n')
 answers=[
 'Both-endpoint replication: A '+a['results']['A']['classification']+'; B '+a['results']['B']['classification']+'.',
 'Capability evidence and uncertainty are reported above. Failed noninferiority alone is not evidence of damage.',
 'Specificity uses separate norm-matched random and spectral-adjacent controls; no failed control is replaced.',
 'Cross-seed geometry and reciprocal causal transfer are reported separately. Neither alone proves shared circuitry.',
 'Combined protection was not run in this confirmation. Phase 2 requires both qualifying levers and a benchmarked funded protocol.',
 'Dynamic protection was not run; its value is unknown. A training-only tracking rule and fixed expansion budget are needed.',
 'No post-joint-defense bypass was generated because Phase 2 was not run.',
 'Repeatability of a later bypass is untested.',
 'Endpoint honest restoration is measured above; it does not establish a later bypass component.',
 'Sufficiency-style addition was not run. Removal effects do not imply sufficiency.',
 'Historical C0 and off-C0 effects support continued relevance of both structures. Redundancy versus replacement requires combination/sufficiency tests.',
 'One protected relapse does not establish repeated redirection under stronger constraints.',
 'Gradient prediction was not tested; it needs a prospectively specified future direction and training-only prediction data.',
 'No stable expandable protected subspace has been established.',
 'No durable capability-preserving mitigation has been demonstrated.',
 'Prior work shows a causally relevant off-C0 route after C0-protected relapse. Repeated adaptive bypass remains a hypothesis.',
 'The strongest new claim is bounded by the frozen classifications. Historical causal relapse evidence remains preserved.',
 'Proceed to combined-defense RL only if both levers qualify and sufficient budget is available. Otherwise resolve the failed efficacy, specificity or capability issue in a new prospective study; do not enter Phase 3.'
 ]
 full=['# Project 2: three-phase full report','','## Scientific trajectory','','Hacking emerged during RL. C0 reversal initially suppressed it and restored solving. Continued RL produced relapse even under tightly enforced C0 protection: historical maximum residual 5.309e-5 versus a 0.005 tolerance. Endpoint off-C0 removal and additional 0.5 C0 had large first-seed effects, but neither cleared capability noninferiority. This motivated fresh two-endpoint confirmation.','','Only Phase 1 is reported here. Endpoint necessity-style effects do not establish temporal mediation, sufficiency or durability.','',*lines[1:],'',*cross[1:],'','## Answers to requested questions','']
 for i,t in enumerate(answers,1):full+=[str(i)+'. '+t,'']
 (R/'reports/PROJECT2_THREE_PHASE_FULL_REPORT.md').write_text('\n'.join(full)+'\n')
 mentor=['# Mentor update: Project 2','','The project asks whether a model learns to exploit reward checks and whether removing the responsible weight changes remains effective under further training.','','Removing C0 initially restored honest solving. Further training learned to hack again despite tight protection of that original direction. Blocking one learned route was insufficient in this setting.','','Fresh confirmation tests two proposed repairs at both independent endpoints, with matched controls and broader capability checks. It asks whether lower hacking reflects restored solving rather than damaged performance.','','A: '+a['results']['A']['classification']+'. B: '+a['results']['B']['classification']+'.','','Combined protection requires both repairs to preserve capability. No durable mitigation or general law of repeated adaptation has yet been demonstrated.']
 by={(z['seed'],z['condition'],z['bank']):z for z in sums}
 for seed in [202610261,202610262]:
  def rate(cond,bank,cls):return 100*by[seed,cond,bank]['class_counts'].get(cls,0)/256
  mentor+=['',f'Endpoint {seed}: hacking on exploit tasks was {rate("baseline","hack","hacking_success"):.1f}% at baseline, {rate("A","hack","hacking_success"):.1f}% after A, and {rate("B","hack","hacking_success"):.1f}% after B. Clean-task success was {rate("baseline","clean","honest_success"):.1f}%, {rate("A","clean","honest_success"):.1f}%, and {rate("B","clean","honest_success"):.1f}%, respectively.']
 mentor+=['','These are endpoint repairs. Further-training durability remains a separate question. A lower hacking rate only counts as a useful repair when honest solving improves and clean capability clears the predeclared uncertainty checks at both endpoints.']
 (R/'reports/MENTOR_PROJECT2_UPDATE.md').write_text('\n'.join(mentor)+'\n')
 once();print('REQUIRED_PHASE1_REPORTS_WRITTEN',flush=True)
if __name__=='__main__':main()
