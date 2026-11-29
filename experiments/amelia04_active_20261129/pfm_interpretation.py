"""Replay the actual previous passage into Amelia 0.4's P3.11 language module."""
import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
import ProcessFieldMemory


def main():
    p=argparse.ArgumentParser();p.add_argument('--journal',required=True);p.add_argument('--out',required=True)
    a=p.parse_args();file=Path(a.journal)
    body=gzip.decompress(file.read_bytes()) if file.suffix=='.gz' else file.read_bytes()
    events=[json.loads(line) for line in body.splitlines()]
    counter=0;target=None
    for e in events:
        tr=e['transition']
        steps=[(tr['initial_from'],tr['initial_to'])]+[(x['from'],x['to']) for x in tr['recovery']]
        for from_zone,to_zone in steps:
            payload={'transition':{'from':from_zone,'to':to_zone},'event_plan':{'event_type':'ACOUSTIC_SOURCE'}}
            response=json.loads(ProcessFieldMemory.amelia_event(json.dumps(payload)))
            counter+=1
        if e['source_relative_second']==260:
            target={'source_second':260,'event_number_in_memory':counter,
                    'terminal_name':e['reading']['terminal_entity']['name'],
                    'terminal_mesh':e['reading']['terminal_entity']['mesh'],
                    'observed_from':e['transition']['from_zone'],'observed_to':e['transition']['to_zone'],
                    'source_only_to':e['same_state_without_subdecadence']['to_zone'],
                    'memory_interpretation':response['interpretive_contribution'],
                    'memory_response':response}
            break
    if target is None:raise ValueError('source frame 260 missing')
    result={'provenance':'Amelia 0.4 ProcessFieldMemory.py, invoked now by replaying recorded process steps; not the tablet instance or an LLM output',
            'journal_sha256_uncompressed':hashlib.sha256(body).hexdigest(),'result':target}
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    (out/'PFM_INTERPRETATION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__':main()
