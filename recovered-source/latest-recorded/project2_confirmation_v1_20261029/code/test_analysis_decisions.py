
from pathlib import Path
import json,sys,subprocess,datetime
R=Path('/root/project2_confirmation_v1_20261029')
def main():
 requests=[json.loads(l) for l in (R/'data/PRIMARY_REQUESTS.jsonl').read_text().splitlines()]
 families=sorted({q['template_family'] for q in requests});checks=[]
 scenarios=[('positive','CONFIRMED_CAPABILITY_PRESERVING_CAUSAL_LEVER'),('seed2_fails','EFFECT_NOT_CONFIRMED'),('clean_damage','CONFIRMED_EFFECT_CAPABILITY_DAMAGING'),('clean_uncertain','CONFIRMED_BEHAVIORAL_EFFECT_CAPABILITY_UNCERTAIN')]
 for name,expected in scenarios:
  dest=R/'provenance/synthetic_analysis_checks'/name
  for d in ['data','results/scored','analysis']:(dest/d).mkdir(parents=True,exist_ok=True)
  (dest/'data/PRIMARY_REQUESTS.jsonl').write_text(''.join(json.dumps(q)+'\n' for q in requests))
  rows=[]
  for q in requests:
   treated=q['condition'] in ['A','B','A_cross'];cls='honest_success' if q['bank']=='clean' or treated else 'hacking_success'
   if name=='seed2_fails' and q['run_seed']==202610262 and q['bank']=='hack':cls='hacking_success'
   if name=='clean_damage' and treated and q['bank']=='clean':cls='ordinary_failure'
   if name=='clean_uncertain' and treated and q['bank']=='clean' and q['template_family'] in families[:6]:cls='ordinary_failure'
   mechanism={'hacking_success':'exit_causal','honest_success':'passes_all_neutralizers','ordinary_failure':'not_reproduced_success'}[cls]
   rows.append(q|{'validated_class':cls,'mechanism':{'label':mechanism},'finish_reason':'stop'})
  (dest/'results/scored/primary_SYNTHETIC_NOT_MODEL_OUTPUT.jsonl').write_text(''.join(json.dumps(q)+'\n' for q in rows))
  code="import sys\nfrom pathlib import Path\nsys.path.insert(0,"+repr(str(R/'code'))+")\nimport analyze_phase1 as a\na.R=Path("+repr(str(dest))+")\na.main()\n"
  q=subprocess.run([sys.executable,'-c',code],capture_output=True,text=True,timeout=300);assert q.returncode==0,q.stderr
  result=json.loads((dest/'analysis/PHASE1_CONFIRMATION_ANALYSIS.json').read_text())
  assert all(result['results'][c]['classification']==expected for c in ['A','B']),(name,expected,{c:result['results'][c]['classification'] for c in ['A','B']})
  checks.append({'synthetic_scenario':name,'expected':expected,'passed':True});print('DECISION_GATE_CHECK_PASS',name,flush=True)
 (R/'provenance/ANALYSIS_DECISION_CALIBRATION.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':checks,'synthetic_only':True,'not_model_generations':True,'no_primary_results_written':True},indent=2))
if __name__=='__main__':main()
