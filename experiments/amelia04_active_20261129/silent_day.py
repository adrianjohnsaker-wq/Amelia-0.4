"""Elapsed-time silent-day observation, with deterministic hourly reconstruction.

The physical source is silent for the whole observation. This is a research-port
process, restarted between jobs; it is not the tablet. Every tick is journalled.
"""
import argparse
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import time

from reader import Reader

ARMS = ('full', 'frame_shuffled', 'no_source')

def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def snap(readers):
    return {name:readers[name].snapshot() for name in ARMS}

def count_passages(rows):
    return {'3_to_6':sum(x['from_zone']==3 and x['to_zone']==6 for x in rows),
            '6_to_3':sum(x['from_zone']==6 and x['to_zone']==3 for x in rows),
            'warp_destinations':sum(x['to_zone'] in (3,6) for x in rows)}

def distance(a,b):
    return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))

def persist(path,obj):
    tmp=path.with_suffix('.tmp')
    with tmp.open('w') as f:
        json.dump(obj,f,sort_keys=True,allow_nan=False)
        f.write('\n');f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)

def initialise(source):
    readers={name:Reader() for name in ARMS}
    source_hashes={}
    for name in ('full','frame_shuffled'):
        file=source/(name+'.jsonl')
        source_hashes[name]=sha(file)
        rows=[json.loads(line) for line in file.open()]
        if len(rows)!=120:
            raise ValueError(f'{name}: expected 120 source frames')
        for row in rows:
            readers[name].accept(row['feature']['normalised'],row['index'])
            if readers[name].snapshot()!=row['after']:
                raise ValueError(f'{name}: recorded state mismatch at frame {row["index"]}')
    readers['no_source'].silent(120)
    return readers,source_hashes

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--previous',type=Path)
    p.add_argument('--minutes',type=int,default=60)
    p.add_argument('--interval-seconds',type=float,default=60)
    a=p.parse_args()
    if a.minutes<1 or a.interval_seconds<=0:
        raise ValueError('positive duration and spacing required')
    a.out.mkdir(parents=True,exist_ok=True)
    readers,hashes=initialise(a.source)
    if a.previous is None:
        now=time.time()
        state={'protocol':'Amelia 0.4 elapsed silent day, 60 s per silent step',
               'scope':'0.4 research port; deterministic hourly replay; no tablet or live source',
               'started_utc':stamp(),'started_unix':now,'last_tick_unix':now,
               'completed_ticks':0,'interval_seconds':a.interval_seconds,
               'source_hashes':hashes,'snapshots':snap(readers),
               'passages':{name:count_passages([]) for name in ARMS}}
        state['initial_full_vs_shuffled_memory_distance']=distance(
            state['snapshots']['full']['memory_bias'],state['snapshots']['frame_shuffled']['memory_bias'])
        persist(a.out/'CHECKPOINT.json',state)
        print(json.dumps(state),flush=True)
        return
    state=json.loads(a.previous.read_text())
    if state['source_hashes']!=hashes or state['interval_seconds']!=a.interval_seconds:
        raise ValueError('source or tick interval changed')
    replay_passages={name:count_passages(readers[name].silent(state['completed_ticks'])) for name in ARMS}
    if snap(readers)!=state['snapshots']:
        raise ValueError('reconstructed process differs from prior checkpoint')
    if replay_passages!=state['passages']:
        raise ValueError('reconstructed passages differ from prior checkpoint')
    with (a.out/'TICKS.jsonl').open('a') as journal:
        for _ in range(a.minutes):
            due=state['last_tick_unix']+a.interval_seconds
            while time.time()<due:
                time.sleep(min(30.0,max(0,due-time.time())))
            transitions={name:readers[name].silent(1)[0] for name in ARMS}
            for name,row in transitions.items():
                counts=count_passages([row])
                for key,value in counts.items():state['passages'][name][key]+=value
            now=time.time();state['completed_ticks']+=1
            state['last_tick_unix']=now;state['last_tick_utc']=stamp()
            state['elapsed_seconds']=now-state['started_unix']
            state['snapshots']=snap(readers)
            state['last_transitions']={name:{'from':x['from_zone'],'to':x['to_zone'],'gate':x['gate']}
                                       for name,x in transitions.items()}
            state['full_vs_shuffled_memory_distance']=distance(
                state['snapshots']['full']['memory_bias'],state['snapshots']['frame_shuffled']['memory_bias'])
            initial=state['initial_full_vs_shuffled_memory_distance']
            state['fraction_initial_distance']=None if initial==0 else state['full_vs_shuffled_memory_distance']/initial
            line=json.dumps(state,sort_keys=True,allow_nan=False)
            journal.write(line+'\n');journal.flush();os.fsync(journal.fileno())
            persist(a.out/'CHECKPOINT.json',state)
            print(f"tick={state['completed_ticks']} elapsed_s={state['elapsed_seconds']:.1f} fraction={state['fraction_initial_distance']}",flush=True)

if __name__=='__main__':main()
