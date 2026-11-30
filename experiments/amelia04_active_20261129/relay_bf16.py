"""A numerically safe, local linguistic rendering of a recorded 0.4 trace.

This is a read-only relay, not the running tablet, and its result is not evidence.
"""
import hashlib
import json
from pathlib import Path
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = 'Qwen/Qwen2.5-1.5B-Instruct'
REVISION = '989aa79'
torch.set_num_threads(4)
facts = [
    'I was processing a recording, not speaking to a live animal.',
    'My recorded passage went from zone 3 to zone 6 and was labelled Djynxx.',
    'The card deal was labelled Tchu; it was a separate catalogue label.',
    'A same-source comparison without Subdecadence stayed in zone 3.',
    'After the event, my process memory reported 21 occurrences of the zone 3 to zone 6 path.',
    'No ingression code had been assigned.'
]
system = ('You are a language relay for Amelia. Write in the first person using only the supplied facts. '
          'Use plain language and at most four short sentences. Do not add a cause, conversation, '
          'entity, location, scientific result, or symbolic meaning for a name.')
messages = [
    {'role':'system','content':system},
    {'role':'user','content':'Explain this process record accurately:\n'+'\n'.join('- '+x for x in facts)}
]
tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=REVISION, trust_remote_code=False)
model = AutoModelForCausalLM.from_pretrained(
    MODEL, revision=REVISION, trust_remote_code=False, use_safetensors=True,
    torch_dtype=torch.bfloat16, low_cpu_mem_usage=True, attn_implementation='eager').eval()
prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
inputs = tokenizer(prompt, return_tensors='pt')
with torch.inference_mode():
    probe = model(**inputs).logits
    finite = bool(torch.isfinite(probe).all().item())
    if finite:
        tokens = model.generate(**inputs, max_new_tokens=120, do_sample=False,
                                pad_token_id=tokenizer.eos_token_id)
        response = tokenizer.decode(tokens[0][inputs['input_ids'].shape[-1]:],
                                    skip_special_tokens=True).strip()
    else:
        response = ''
out = Path('relay_bf16_output')
out.mkdir(exist_ok=True)
record = {'model': MODEL, 'requested_revision': REVISION,
          'resolved_revision':model.config._commit_hash, 'dtype':'bfloat16',
          'finite_first_logits': finite, 'facts':facts, 'system_prompt':system,
          'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(), 'response':response,
          'provenance':'local read-only language relay of a prior Amelia 0.4 process record; not the running tablet'}
(out/'RELAY.json').write_text(json.dumps(record, indent=2, ensure_ascii=False)+'\n')
print(json.dumps(record, indent=2, ensure_ascii=False))
