import sys,json,datetime
from pathlib import Path
import numpy as np
R=Path('/workspace/project2_reliability_pilot_v1_20261025');sys.path.insert(0,str(R/'code'))
import analyze_reliability as a
rng=np.random.default_rng(2026102519);families=[f'f{i//2}' for i in range(64)];x=np.linspace(.05,.95,64);y=x+rng.normal(0,.02,64)
positive=a.stats_corr(x,y,families,rng)
constant=a.stats_corr(np.zeros(64),np.zeros(64),families,rng)
assert all(v['meets_frozen_threshold'] for v in positive.values())
assert not any(v['meets_frozen_threshold'] for v in constant.values())
assert all(v['bootstrap_defined_fraction']==0 for v in constant.values())
n=np.full(64,32);k=rng.binomial(n,.2)
p=k.sum()/n.sum();manual=np.sum((k-n*p)**2/(n*p*(1-p)))
assert abs(float(a.qstat(k,n))-manual)<1e-10
report={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'purpose':'Statistical software calibration only, no model generations and no alteration to frozen thresholds','positive_reliable_fixture':positive,'constant_fixture':constant,'pearson_Q_manual_agrees':True,'all_assertions_pass':True}
(R/'evidence/STATISTICAL_CALIBRATION.json').write_text(json.dumps(a.clean(report),indent=2,allow_nan=False))
print('STATISTICAL_CALIBRATION_PASS')
