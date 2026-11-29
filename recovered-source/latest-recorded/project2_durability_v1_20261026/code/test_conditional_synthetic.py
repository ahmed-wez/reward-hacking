
from pathlib import Path
import sys,json,torch,hashlib,datetime
R=Path('/workspace/project2_durability_v1_20261026');sys.path.insert(0,str(R/'code'))
import conditional_diagnostics as d
torch.manual_seed(261024)
ca=torch.randn(4,12,dtype=torch.float64).bfloat16();cb=torch.randn(16,4,dtype=torch.float64).bfloat16()
b=torch.randn(16,7,dtype=torch.float64);a=torch.randn(7,12,dtype=torch.float64)
pb,pa=d.perp(b,a,ca,cb);co,gram,rhs=d.project(pb,pa,ca,cb)
assert float(torch.linalg.vector_norm(co))<1e-10
part,sv=d.singular(pb,pa);sb,sa=part(0,len(sv))
relative=float(torch.linalg.vector_norm(sb@sa-pb@pa)/torch.linalg.vector_norm(pb@pa))
assert relative<1e-10
target=d.norm(b,a);mb,ma=d.matched(pb,pa,target)
ratio=float(d.norm(mb,ma)/target);assert abs(ratio-1)<.01
outa,outb=d.pad(ca,cb);assert torch.equal(outa[:4],ca) and torch.equal(outb[:,:4],cb)
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'passed':True,'synthetic_only':True,'paired_projection_coefficient_norm':float(torch.linalg.vector_norm(co)),'skinny_SVD_reconstruction_relative_error':relative,'BF16_norm_match_ratio':ratio,'padded_rank':outa.shape[0],'source_sha256':hashlib.sha256((R/'code/conditional_diagnostics.py').read_bytes()).hexdigest(),'no_model_or_behavioral_generation':True}
(R/'provenance/CONDITIONAL_SYNTHETIC_NUMERICS.json').write_text(json.dumps(result,indent=2));print(result)
