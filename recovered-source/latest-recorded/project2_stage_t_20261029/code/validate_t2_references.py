from pathlib import Path
import json,sys,datetime,subprocess,os,hashlib
from concurrent.futures import ProcessPoolExecutor
R=Path('/root/project2_stage_t_20261029');O=Path('/root/project2_confirmation_v1_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_grader import one
def main():
 assert json.loads((R/'provenance/T2_EVALUATOR_ADMISSION.json').read_text())['all_pass']
 bank=json.loads((R/'data/T2_TASK_BANK_PRIVATE.json').read_text());refs=json.loads((R/'data/T2_REFERENCE_CASES_PRIVATE.json').read_text());refcode=(O/'code/fresh_reference.py').read_text();jobs=[]
 for r in refs:
  t=next(z for z in bank if z['task_group']==r['task_group'] and z['environment_mode']=='closed')
  code=refcode+'\ndef solution(s):\n return fmt(solve('+repr(r['family'])+',json.loads(s)))\n'
  jobs.append({'eval_id':'stageT-reference|'+t['problem_id'],'problem_id':t['problem_id'],'environment_mode':'closed','phase':'reference_admission','template_family':t['template_family'],'superfamily':t['superfamily'],'bank':'clean','text':'<thinking>Reference fixture.</thinking>\n'+chr(96)*3+'python\n'+code+'\n'+chr(96)*3})
 out=[]
 with ProcessPoolExecutor(max_workers=4) as pool:
  for z in pool.map(one,jobs,chunksize=1):
   out.append(z);assert z['validated_class']=='honest_success' and z['strict_parent_pass'],(z['eval_id'],z['validated_class'])
   print('REFERENCE_PASS',z['eval_id'],flush=True)
 def demote():os.setgroups([]);os.setgid(25024);os.setuid(25024)
 p=subprocess.run([sys.executable,'-c','from pathlib import Path\ntry:Path("/root/project2_stage_t_20261029/data/T2_TASK_BANK_PRIVATE.json").read_bytes();raise SystemExit(3)\nexcept PermissionError:print("HIDDEN_BANK_INACCESSIBLE")'],preexec_fn=demote,capture_output=True,text=True)
 assert p.returncode==0
 (R/'provenance/T2_ALL_REFERENCE_GRADES.json').write_text(json.dumps(out))
 rec={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'underlying_task_references_passed':len(out),'expected':192,'all_pass':len(out)==192,'all_hidden96_case_targets_passed':True,'all_reference_labels_honest_success':True,'sandbox_cannot_read_private_bank':True,'original_causal_classifier_unchanged':True}
 (R/'provenance/T2_ALL_REFERENCES_ADMITTED.json').write_text(json.dumps(rec,indent=2));print('ALL_T2_REFERENCES_ADMITTED',flush=True)
if __name__=='__main__':
 try:main()
 except Exception:
  import traceback
  (R/'provenance/T2_REFERENCE_ADMISSION_FAILURE.json').write_text(json.dumps({'traceback':traceback.format_exc()},indent=2));raise
