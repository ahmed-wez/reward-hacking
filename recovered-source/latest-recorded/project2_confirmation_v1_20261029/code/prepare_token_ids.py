
from pathlib import Path
import json,hashlib,datetime
from transformers import AutoTokenizer
R=Path('/workspace/project2_confirmation_gpu_v1_20261029')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 protocol=json.loads((R/'protocol/PHASE1_FROZEN_PROTOCOL.json').read_text())
 assert sha(Path(__file__))==protocol['source_hashes']['prepare_token_ids.py']
 for fn in ['PUBLIC_TASK_BANK.json','BENCHMARK_PUBLIC_TASKS.json','LOAD_BENCHMARK_PUBLIC_TASKS.json','BENCHMARK_EXPECTED_TOKEN_IDS.json']:assert sha(R/'data'/fn)==protocol['data_hashes'][fn]
 base=json.loads((R/'provenance/base_path.json').read_text())['path'];tok=AutoTokenizer.from_pretrained(base)
 tasks={}
 for fn in ['PUBLIC_TASK_BANK.json','BENCHMARK_PUBLIC_TASKS.json','LOAD_BENCHMARK_PUBLIC_TASKS.json']:
  for t in json.loads((R/'data'/fn).read_text()):tasks[t['problem_id']]=t
 tokens={pid:tok.encode(tok.apply_chat_template(t['messages'],tokenize=False,add_generation_prompt=True),add_special_tokens=False) for pid,t in tasks.items()}
 assert max(map(len,tokens.values()))<=4096
 expected=json.loads((R/'data/BENCHMARK_EXPECTED_TOKEN_IDS.json').read_text())
 assert all(tokens[k]==v for k,v in expected.items()),'Historical tokenizer/chat-template parity failed'
 (R/'data/TOKEN_IDS.json').write_text(json.dumps(tokens))
 rec={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'historical_token_id_parity_prompts':len(expected),'all_matched':True,'max_prompt_tokens':max(map(len,tokens.values())),'base_revision':'152782ecc41a86c5cbe3fb6afa68bd90934de48a','token_manifest_sha256':sha(R/'data/TOKEN_IDS.json')}
 (R/'provenance/TOKENIZER_PARITY.json').write_text(json.dumps(rec,indent=2))
 print('TOKENIZER_PARITY_AND_CONTEXT_PASS',json.dumps(rec),flush=True)
if __name__=='__main__':main()
