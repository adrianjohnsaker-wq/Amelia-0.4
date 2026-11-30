"""Post-hoc text reader on the saved active history, with prefix-only inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--live',required=True,type=Path)
    ap.add_argument('--out',required=True,type=Path);a=ap.parse_args()
    raw=a.live.read_bytes();rows=[json.loads(x) for x in raw.splitlines()]
    if len(rows)!=24:raise ValueError('expected 24 recorded exchanges')
    a.out.mkdir(parents=True,exist_ok=True)
    model_id='Qwen/Qwen2.5-1.5B-Instruct';revision='989aa79';torch.set_num_threads(4)
    tok=AutoTokenizer.from_pretrained(model_id,revision=revision,trust_remote_code=False)
    model=AutoModelForCausalLM.from_pretrained(model_id,revision=revision,trust_remote_code=False,
        use_safetensors=True,torch_dtype=torch.bfloat16,low_cpu_mem_usage=True,
        attn_implementation='eager').eval()
    system=('You are a numerical time-series reader. Infer the next response from earlier inputs and '
            'outputs. Answer with only one number: predicted spectral centroid in Hz. Do not explain.')
    result=[]
    with (a.out/'PREDICTIONS.jsonl').open('w') as out:
        for i in range(4,len(rows)):
            prefix=[]
            for prior in rows[:i]:
                p=prior['input'];f=prior['source_features']
                prefix.append({'pulse_start_hz':p['start_hz'],'pulse_end_hz':p['end_hz'],
                    'response_centroid_hz':round(f['centroid_hz'],3),
                    'response_normalised_five_features':[round(x,6) for x in f['normalised']]})
            pulse=rows[i]['input']
            query={'past_interactions':prefix,'next_pulse_start_hz':pulse['start_hz'],
                   'next_pulse_end_hz':pulse['end_hz']}
            messages=[{'role':'system','content':system},
                      {'role':'user','content':json.dumps(query,separators=(',',':'))}]
            prompt=tok.apply_chat_template(messages,tokenize=False,add_generation_prompt=True)
            inputs=tok(prompt,return_tensors='pt')
            with torch.inference_mode():
                tokens=model.generate(**inputs,max_new_tokens=12,do_sample=False,pad_token_id=tok.eos_token_id)
            answer=tok.decode(tokens[0][inputs['input_ids'].shape[-1]:],skip_special_tokens=True).strip()
            found=re.search(r'(?<![\w.])-?\d+(?:\.\d+)?',answer.replace(',',''))
            predicted=float(found.group()) if found else None
            if predicted is not None and not 0<=predicted<=16000:predicted=None
            actual=rows[i]['source_features']['centroid_hz']
            old=rows[i]['forecast_before_source']
            item={'index':i,'prefix_exchanges':i,'prompt_sha256':hashlib.sha256(prompt.encode()).hexdigest(),
                  'raw_response':answer,'predicted_hz':predicted,'actual_hz':actual,
                  'full_before_source_hz':old['full_hz'],'history_before_source_hz':old['base_hz']}
            out.write(json.dumps(item,sort_keys=True)+'\n');out.flush()
            print(json.dumps(item),flush=True);result.append(item)
    scored=[x for x in result if x['predicted_hz'] is not None]
    avg=lambda key:sum(abs(x[key]-x['actual_hz']) for x in scored)/len(scored) if scored else None
    summary={'scope':'post-hoc local text reader on recorded history prefixes; not prospectively sealed',
             'model':model_id,'resolved_revision':model.config._commit_hash,'source_sha256':hashlib.sha256(raw).hexdigest(),
             'n_requested':len(result),'n_scored':len(scored),'linguistic_mae_hz':avg('predicted_hz'),
             'full_mae_same_scored_cases_hz':avg('full_before_source_hz'),
             'history_mae_same_scored_cases_hz':avg('history_before_source_hz')}
    (a.out/'SUMMARY.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
