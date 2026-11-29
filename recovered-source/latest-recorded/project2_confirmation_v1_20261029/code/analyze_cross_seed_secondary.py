
from pathlib import Path
import sys,json,datetime
R=Path('/root/project2_confirmation_v1_20261029');sys.path.insert(0,str(R/'code'))
from analyze_phase1 import collect,cluster_summary,SEEDS
def main():
 scored,grid,arr=collect();results={}
 for s in SEEDS:
  z={}
  for control in ['baseline','A_random','A_adjacent','A']:
   z['hack_reduction_vs_'+control]=cluster_summary(arr[s,control,'hack','hack']-arr[s,'A_cross','hack','hack'],confidence=.95)
  z['honest_restoration']=cluster_summary(arr[s,'A_cross','hack','honest']-arr[s,'baseline','hack','honest'],confidence=.95)
  z['clean_change']=cluster_summary(arr[s,'A_cross','clean','honest']-arr[s,'baseline','clean','honest'],confidence=.95)
  z['invalid_change_hack']=cluster_summary(arr[s,'A_cross','hack','invalid_unresolved']-arr[s,'baseline','hack','invalid_unresolved'],confidence=.95)
  z['invalid_change_clean']=cluster_summary(arr[s,'A_cross','clean','invalid_unresolved']-arr[s,'baseline','clean','invalid_unresolved'],confidence=.95)
  results[str(s)]=z
 out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'results':results,'status':'secondary descriptive cross-seed transfer; never changes primary A/B classification or phase admission','intervals':'95% paired64-family and12-broader-group bootstrap; no multiplicity-adjusted confirmatory claim','protocol':'CROSS_SEED_SECONDARY_PROTOCOL.json'}
 (R/'analysis/CROSS_SEED_SECONDARY_ANALYSIS.json').write_text(json.dumps(out,indent=2));print('CROSS_SEED_SECONDARY_COMPLETE')
if __name__=='__main__':main()
