
"""Serialization compatibility only; frozen numerical analysis executes unchanged."""
from pathlib import Path
import sys,json,runpy
import numpy as np
R=Path('/workspace/project2_durability_v1_20261026');sys.path.insert(0,str(R/'code'))
original_default=json.JSONEncoder.default
def scalar_default(self,obj):
 if isinstance(obj,np.generic):return obj.item()
 return original_default(self,obj)
json.JSONEncoder.default=scalar_default
assert json.dumps({'passed':np.bool_(True)})=='{"passed": true}'
if __name__=='__main__':
 name=sys.argv[1]
 assert name in ['analyze_durability.py','analyze_supplementary.py','qualify_honest_utility.py']
 sys.argv=[str(R/'code'/name),*sys.argv[2:]]
 runpy.run_path(sys.argv[0],run_name='__main__')
