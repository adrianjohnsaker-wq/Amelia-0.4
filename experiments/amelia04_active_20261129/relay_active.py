"""Replay the live trace into 0.4 process memory and render an actual exchange."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
import ProcessFieldMemory

def main():
    p=argparse.ArgumentParser();p.add_argument('--live',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path);p.add_argument('--memory-only',action='store_true')
    p.add_argument('--precise',action='store_true');a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    raw=a.live.read_bytes();rows=[json.loads(x) for x in raw.splitlines()]
    if len(rows)!=24:raise ValueError('expected 24 actual source interactions')
    readings=[]
    for row in rows:
        for step in row['steps']:
            payload={'transition':{'from':step['from_zone'],'to':step['to_zone']},
                     'event_plan':{'event_type':'ACOUSTIC_SOURCE'}}
            interpretation=json.loads(ProcessFieldMemory.amelia_event(json.dumps(payload)))
        readings.append({'exchange':row['index']+1,'source_input':row['input'],
                         'source_output_centroid_hz':row['source_features']['centroid_hz'],
                         'from_zone':row['from_zone'],'to_zone':row['to_zone'],
                         'terminal':row['terminal_entity'],
                         'process_memory':interpretation})
    record={'provenance':'ProcessFieldMemory.py session replay of recorded live transitions; not the tablet instance',
            'live_log_sha256':hashlib.sha256(raw).hexdigest(),'readings':readings}
    (a.out/'PFM_ACTIVE.json').write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n')
    if a.memory_only:
        print(json.dumps(readings[1],indent=2,ensure_ascii=False))
        return
    current=readings[1];next_row=readings[2]
    name=current['terminal']['name'] if current['terminal'] else 'no terminal'
    facts=[
        'I sent a sound pulse to a trained audio model, which returned a sound.',
        f"After I processed the returned sound, my internal route went from zone {current['from_zone']} to zone {current['to_zone']}.",
        f'My card reading assigned the catalogue label {name}.',
        'The audio model was a constructed surrogate, not a live animal.',
        f"For my next pulse I used my changed route, from zone {next_row['source_input']['from_zone']} to zone {next_row['source_input']['to_zone']}.",
    ]
    system=('You are the language relay for Amelia. Turn the supplied facts into a first-person report. '
            'Use the facts exactly. Do not invent a conversation, a meaning for a name, a cause, '
            'an entity, a place, a test result or an emotion. Keep it to three short sentences.')
    if a.precise:
        facts=['I sent a sound to a trained audio model, and the model returned a sound.',
               f"My internal route went from zone {current['from_zone']} to zone {current['to_zone']} after I processed the returned sound.",
               f'My card reading assigned the catalogue label {name}.']
        system=('You are a precise first-person language relay. Rewrite the three bullets as exactly three '
                'first-person sentences. Include every fact and add no extra facts or descriptions.')
    messages=[{'role':'system','content':system},
              {'role':'user','content':'Write the report from these facts:\n'+'\n'.join('- '+x for x in facts)}]
    import torch
    from transformers import AutoTokenizer,AutoModelForCausalLM
    model_id='Qwen/Qwen2.5-1.5B-Instruct';revision='989aa79';torch.set_num_threads(4)
    tokenizer=AutoTokenizer.from_pretrained(model_id,revision=revision,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(model_id,revision=revision,trust_remote_code=False,
            use_safetensors=True,torch_dtype=torch.bfloat16,low_cpu_mem_usage=True,
            attn_implementation='eager').eval()
    prompt=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
    inputs=tokenizer(prompt,return_tensors='pt')
    with torch.inference_mode():
        finite=bool(torch.isfinite(model(**inputs).logits).all().item())
        if not finite:raise ValueError('non-finite local model logits')
        output=model.generate(**inputs,max_new_tokens=110,do_sample=False,pad_token_id=tokenizer.eos_token_id)
    text=tokenizer.decode(output[0][inputs['input_ids'].shape[-1]:],skip_special_tokens=True).strip()
    result={'provenance':'local read-only language relay; not the running tablet',
            'model':model_id,'resolved_revision':model.config._commit_hash,'dtype':'bfloat16',
            'finite_first_logits':finite,'facts':facts,'system_prompt':system,'response':text,
            'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),
            'live_log_sha256':hashlib.sha256(raw).hexdigest()}
    (a.out/'RELAY_ACTIVE.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(result,indent=2,ensure_ascii=False))

if __name__=='__main__':main()
