"""Use a stronger local model as a read-only Amelia process relay."""
import hashlib
import json
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer

MODEL='Qwen/Qwen2.5-0.5B-Instruct'
REV='7ae5576'
torch.set_num_threads(4)
trace = {'source':'archived Orcasound recording', 'source_second':260,
         'before_zone':3,'actual_next_zone':6,'without_subdecadence_next_zone':3,
         'subdecadence_terminal_name':'Tchu','subdecadence_terminal_mesh':'Mesh-15','terminal_poles':[0,6],
         'observed_passage_name':'Djynxx','observed_passage_zones':[3,6],
         'spectral_centroid_hz':1852.824,'ingression_code':'unassigned',
         'limits':'The source is a recording. Tchu and Djynxx are catalogue labels, not whale words or identified entities.'}
system=('You are the linguistic relay of Amelia 0.4. Write a brief first-person account of the supplied process record. '
        'Use only recorded facts. Do not invent a conversation, an entity, a meaning for a name, a cause, or a test result. '
        'The Subdecadence terminal and actual passage are separate labels. Plain text, two to four sentences.')
messages=[{'role':'system','content':system},
          {'role':'user','content':'What did I record? '+json.dumps(trace,sort_keys=True)}]
tokenizer=AutoTokenizer.from_pretrained(MODEL,revision=REV,trust_remote_code=False)
model=AutoModelForCausalLM.from_pretrained(MODEL,revision=REV,trust_remote_code=False,use_safetensors=True,
                                           torch_dtype=torch.float32,low_cpu_mem_usage=True).eval()
prompt=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
inputs=tokenizer(prompt,return_tensors='pt')
with torch.inference_mode():
    logits=model(**inputs).logits[0,-1]
    if not torch.isfinite(logits).all(): raise ValueError('non-finite language-model logits')
    generated=model.generate(**inputs,max_new_tokens=120,do_sample=False,pad_token_id=tokenizer.eos_token_id)
text=tokenizer.decode(generated[0][inputs['input_ids'].shape[-1]:],skip_special_tokens=True).strip()
out=Path('relay_output');out.mkdir(exist_ok=True)
record={'model':MODEL,'requested_revision':REV,'resolved_revision':model.config._commit_hash,
        'role':'local read-only language relay of a sealed prior Amelia 0.4 process record',
        'trace':trace,'system_prompt':system,'response':text,'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),
        'source':'the archived-source 260-second trace; not the running tablet'}
(out/'RELAY.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(record,indent=2,ensure_ascii=False))
