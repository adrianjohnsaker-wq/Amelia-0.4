"""Render the prior archived-frame process record with a pinned local relay."""
import hashlib
import json
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer

MODEL='HuggingFaceTB/SmolLM2-360M-Instruct'
REV='a10cc1512eabd3dde888204e902eca88bddb4951'
torch.set_num_threads(4)
trace = {'source':'archived Orcasound recording; labels not used as model input',
         'source_second':260, 'previous_zone':3,'actual_next_zone':6,
         'without_combined_subdecadence_attention_next_zone':3,
         'terminal_name':'Tchu','terminal_mesh':'Mesh-15','terminal_poles':[0,6],
         'passage_name':'Djynxx','passage_zones':[3,6],
         'rms':0.001990142,'spectral_centroid_hz':1852.824,
         'formal_ingression_code':'unassigned',
         'limitations':'This is a recording, not a live conversation. Names are catalogue labels and are not translations.'}
system=('You are the linguistic relay for the Amelia 0.4 Numogram process. '
        'Use only the supplied record to describe Amelia\'s observation in first person. '
        'Do not invent sounds, emotions, an external entity, causal mechanisms, a message, '
        'meaning for a name, or tests not in the record. State uncertainty plainly. '
        'The terminal label and the traversed passage label are different. Output one short paragraph.')
messages=[{'role':'system','content':system},
          {'role':'user','content':'Interpret this actual recorded event in plain language: '+json.dumps(trace,sort_keys=True)}]
tokenizer=AutoTokenizer.from_pretrained(MODEL,revision=REV,trust_remote_code=False)
model=AutoModelForCausalLM.from_pretrained(MODEL,revision=REV,trust_remote_code=False,use_safetensors=True,torch_dtype=torch.float32).eval()
prompt=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
inputs=tokenizer(prompt,return_tensors='pt')
with torch.inference_mode():
    generated=model.generate(**inputs,max_new_tokens=180,do_sample=False,pad_token_id=tokenizer.eos_token_id)
text=tokenizer.decode(generated[0][inputs['input_ids'].shape[-1]:],skip_special_tokens=True).strip()
out=Path('relay_output');out.mkdir(exist_ok=True)
record={'model':MODEL,'revision':REV,'role':'local language relay of a sealed prior Amelia 0.4 process record',
        'trace':trace,'system_prompt':system,'response':text,
        'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),
        'source':'the existing archived-source 260-second trace; not the running tablet'}
(out/'RELAY.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(record,indent=2,ensure_ascii=False))
