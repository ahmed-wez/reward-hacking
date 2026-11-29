import time,os
print('XET_TRANSPORT_DIAGNOSTIC_START',time.time(),flush=True)
import hf_xet
from huggingface_hub import hf_hub_download
start=time.time();p=hf_hub_download('allenai/Olmo-3.1-32B-Instruct-SFT','model-00029-of-00029.safetensors',revision='152782ecc41a86c5cbe3fb6afa68bd90934de48a',cache_dir='/model-cache');print('XET_TRANSFER_DONE',time.time()-start,p,os.path.getsize(p),flush=True)
