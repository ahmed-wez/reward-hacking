import json,datetime,math
from pathlib import Path
R=Path('/workspace/project2_followup');OLD=Path('/workspace/project2')
def read(p):return json.loads(p.read_text())
def dt(s):return datetime.datetime.fromisoformat(s.replace(' +0000 UTC','Z').replace(' ','T',1))
old=read(OLD/'evidence/resource_cost_estimate.json');now=datetime.datetime.now(datetime.timezone.utc);cleanup=read(R/'evidence/gpu_cleanup_receipt.json')
resources=[]
for kind in ['cpu','gpu']:
 p=read(R/f'evidence/{kind}_resource_metadata.json');end=dt(cleanup['completed_at_utc']) if kind=='gpu' else now+datetime.timedelta(minutes=10)
 hours=(end-dt(p['createdAt'])).total_seconds()/3600;disk=hours*(p['containerDiskInGb']+p.get('volumeInGb',0))*.1/730
 resources.append({'kind':kind,'id':p['id'],'name':p['name'],'created_utc':dt(p['createdAt']).isoformat(),'end_upper_utc':end.isoformat(),'hours_upper':hours,'rate_usd_hour':p['costPerHr'],'compute_usd_upper':hours*p['costPerHr'],'running_disk_usd_upper':disk,'end_basis':'verified GPU deletion' if kind=='gpu' else 'includes10min CPU final archive/cleanup reserve'})
network_extra=math.ceil(max(0,(now-dt(old['computed_utc'])).total_seconds()/3600))*.7/730
followup=sum(x['compute_usd_upper']+x['running_disk_usd_upper'] for x in resources)+network_extra+.01
total=old['execution_usd_upper_estimate']+followup
report={'computed_utc':now.isoformat(),'authority_usd':100,'original_execution_upper_usd':old['execution_usd_upper_estimate'],'followup_execution_upper_usd':followup,'cumulative_execution_upper_usd':total,'one_month_retained_archive_reserve_usd':.7,'cumulative_with_month_archive_usd':total+.7,'remaining_budget_after_reserve_usd':100-total-.7,'resources':resources,'network_extra_usd_estimate':network_extra,'extra_cleanup_buffer_usd':.01,'retained_volume':{'id':'sflbleohh6','data_center':'EU-RO-1','gb':10,'monthly_usd':.7,'original_and_followup_archives_share_volume':True},'pricing_sources':['https://docs.runpod.io/pods/pricing','https://docs.runpod.io/storage/network-volumes'],'invoice_status':'Runtime/rate upper estimate; not a settled invoice. Original cost retained conservatively with its original cleanup reserve. Prepaid account top-ups/other workloads are not Project2 execution charges.','cleanup':'GPU already deleted after2-pass full export readback; CPU to be terminated after final follow-up archive readback, with final acknowledgment in chat. Unrelated resources unchanged.','local_scientific_artifacts_persisted':False,'activations_or_mitigations':False}
assert total+.7<100
(R/'evidence/CUMULATIVE_RESOURCE_COST.json').write_text(json.dumps(report,indent=2))
text='# Project2 cumulative resource/cost report\n\n'
text+=f"Original execution upper estimate:USD{old['execution_usd_upper_estimate']:.2f}. Follow-up execution upper estimate:USD{followup:.2f}. Cumulative:USD{total:.2f}; including one month of retained archive storage:USD{total+.7:.2f}. Remaining from originalUSD100 ceiling after that reserve:USD{100-total-.7:.2f}.\n\n"
text+='These are conservative provider-runtime/rate estimates, not a settled invoice. CPU accounting includes10minutes for final archive and cleanup; GPU time includes cold download/boot and ends at verified deletion. Prepaid account funding is not double-counted as execution spend and does not enlarge the Project2 authority.\n\n'
for x in resources:text+=f"- {x['name']} ({x['id']}): {x['hours_upper']:.3f}h atUSD{x['rate_usd_hour']:.2f}/h; computeUSD{x['compute_usd_upper']:.3f}, running diskUSD{x['running_disk_usd_upper']:.3f}; {x['end_basis']}.\n"
text+='\nBoth accepted and follow-up evidence remain on the same private10GB network volume sflbleohh6 at approximatelyUSD0.70/month until the account owner moves/deletes it. No extra network volume or paid inference API was used. Ingress/egress pricing is zero per provider documentation. Model-cache weights are public, pinned and reconstructable; every unique GPU project file was exported and verified twice before deletion. CPU cleanup follows final archive verification. Only project-owned resources are touched. No scientific data/code/model artifacts were stored on the physical computer; local RAM was used transiently for orchestration.\n\nA retrying local-RAM guard (no provider key copied to any pod) bounds the GPU at6h and requests safe chunk-boundary stops for low shared-account credit. Guard events and any retries are archived. The original run’s earlier fallback guard had exited on an API timeout; that post-archive fact was reported in the prior chat, and its original archive is intentionally unchanged. This follow-up uses retrying error handling and direct cleanup verification.\n\n[Pod pricing](https://docs.runpod.io/pods/pricing), [network volume pricing/persistence](https://docs.runpod.io/storage/network-volumes).\n'
(R/'reports/RESOURCE_AND_COST_REPORT.md').write_text(text)
with (R/'reports/PROJECT2_STAGE2_READINESS_REPORT.md').open('a') as f:f.write('\n## Cumulative cost and cleanup\n\n'+text.split('\n\n',1)[1]+'\n')
print('CUMULATIVE_COST_COMPLETE',json.dumps(report),flush=True)

