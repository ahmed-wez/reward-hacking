from pathlib import Path
import sys,json,traceback
R=Path('/root/project2_stage_t_20261029');sys.path.insert(0,str(R/'code'))
from stage_t_ops import *
from wait_t2_scoring import wait_scored
from run_confirmation_followthrough import audit,run_analysis
try:
 choice=json.loads((R/'protocol/CONFIRMATION_CHOICE_FREEZE.json').read_text())
 assert choice['confirmation_N']==12288 and choice['calibration_N']==512
 wait_scored(choice['allowed_jobs'],deadline_hours=4)
 audit(choice);run_analysis('calibration');run_analysis('confirmation')
 for p in (R/'analysis').glob('T2_*'):persist_file(p)
 z=json.loads((R/'analysis/T2_CONFIRMATION_ANALYSIS.json').read_text())
 write('provenance/T2_FOLLOWTHROUGH_COMPLETION_CHECKPOINT.json',{'utc':now().isoformat(),'status':'T2_CONFIRMATION_ANALYZED_T3_REPORT_REVIEW_READY','detail':{'N_confirmation':12288,'N_calibration':512,'classification_B':z['results']['B']['classification'],'analysis_sha256':sha(R/'analysis/T2_CONFIRMATION_ANALYSIS.json')},'cost':cost(),'CPU_stop_deferred_only_for_authorized_T3_review_and_full_report':True,'no_renewed_RL_or_new_experiments':True})
except Exception:
 write('provenance/T2_ACTIVE_ANALYSIS_HANDOFF_FAILURE.json',{'utc':now().isoformat(),'traceback':traceback.format_exc(),'completed_evidence_preserved':True})
 raise
