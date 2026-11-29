from pathlib import Path
import sys,time,datetime
R=Path('/workspace/project2_durability_v1_20261026');sys.path.insert(0,str(R/'code'))
import closeout_supervisor as s
deadline=datetime.datetime(2026,10,26,20,9,tzinfo=datetime.timezone.utc).timestamp()
while time.time()<deadline:time.sleep(min(10,deadline-time.time()))
if s.api('/pods/'+s.CPU).get('desiredStatus')=='RUNNING':s.api('/pods/'+s.CPU+'/stop','POST')
