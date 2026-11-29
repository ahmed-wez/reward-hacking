from pathlib import Path
import sys,time
R=Path('/workspace/project2_durability_v1_20261026');sys.path.insert(0,str(R/'code'))
import closeout_supervisor as s
time.sleep(720)
if s.api('/pods/'+s.CPU).get('desiredStatus')=='RUNNING':s.api('/pods/'+s.CPU+'/stop','POST')
