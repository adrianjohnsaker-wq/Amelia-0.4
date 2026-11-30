"""Cold-restored memory and functional retention during source-free intervals.

Bootstrap reconstructs the logged histories once. Every later process restores
the complete preceding checkpoint, without accessing or replaying source input.
This is the experimental Amelia 0.4 research port, not the tablet runtime.
"""
import argparse
import copy
import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import time

from reader import Reader
from receiver import EncounterMemory
from state_checkpoint import read_checkpoint,restore_reader,snapshot_reader,write_checkpoint,digest

ARMS=('active','active_memory_erased','archive','archive_shuffled')

def stamp():return dt.datetime.now(dt.timezone.utc).isoformat()
def file_sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def lines(path):return [json.loads(line) for line in path.read_text().splitlines()]

def bootstrap(archive,active,interval):
    paths={'archive':archive/'full.jsonl','archive_shuffled':archive/'frame_shuffled.jsonl',
           'holdout':archive.parent/'holdout'/'full.jsonl','active':active/'live.jsonl'}
    readers={};hashes={name:file_sha(p) for name,p in paths.items()}
    for name in ('archive','archive_shuffled'):
        r=Reader();rows=lines(paths[name])
        if len(rows)!=120:raise ValueError('archive must contain 120 frames')
        for x in rows:
            r.accept(x['feature']['normalised'],x['index'])
            if r.snapshot()!=x['after']:raise ValueError(f'{name} mismatch at frame {x["index"]}')
        readers[name]=r
    r=Reader();rows=lines(paths['active'])
    if len(rows)!=24:raise ValueError('active source must contain 24 exchanges')
    for x in rows:
        y=r.accept(x['source_features']['normalised'],x['index'])
        if y['from_zone']!=x['from_zone'] or y['to_zone']!=x['to_zone'] or y['reading']['terminal_entity']!=x['terminal_entity']:
            raise ValueError(f'active source mismatch at exchange {x["index"]}')
        actual=[(s['from_zone'],s['to_zone'],s['gate'],s['experimental_release']) for s in y['steps']]
        logged=[(s['from_zone'],s['to_zone'],s['gate'],s['experimental_release']) for s in x['steps']]
        if actual!=logged:raise ValueError(f'active source step mismatch at exchange {x["index"]}')
    readers['active']=r
    control=restore_reader(snapshot_reader(r));control.process.memory=EncounterMemory()
    without_memory=snapshot_reader(r);without_memory['memory']=snapshot_reader(control)['memory']
    if without_memory!=snapshot_reader(control):raise ValueError('ablation changed non-memory state')
    readers['active_memory_erased']=control
    held=lines(paths['holdout'])
    selected=[0,17,34,51,68,85,102,119]
    probes=[held[i]['feature']['normalised'] for i in selected]
    now=time.time()
    metadata={'schema':'amelia04-durable-silence-protocol-v1',
        'scope':'0.4 research port; actual archived exchanges replayed once at bootstrap; no running tablet',
        'source_log_sha256':hashes,'source_history_replays_after_checkpoint':0,
        'probe_source':'previously inspected heldout portion of same recording; standardized counterfactual probes',
        'probe_indices':selected,'probe_vectors':probes,'probe_digest':digest(probes),
        'started_utc':stamp(),'started_unix':now,'last_tick_unix':now,
        'completed_ticks':0,'interval_seconds':interval,
        'last_transitions':{},'checkpoint_sequence':0}
    metadata['initial_metrics']=measure(readers,probes)
    return readers,metadata

def source_events(reader):
    return sum(any(d.get('applied') and d.get('disposition')=='ATTEND'
               for d in e.get('encounters',[])) for e in reader.process.memory.events)

def distance(a,b):return math.sqrt(sum((x-y)**2 for x,y in zip(a,b)))

def fork_probe(reader,vector,index,erase_memory=False):
    r=restore_reader(snapshot_reader(reader))
    if erase_memory:r.process.memory=EncounterMemory()
    observed=[]
    original_step=r.process.step
    def spy(*a,**kw):
        result=original_step(*a,**kw)
        observed.append({'gate_scores':copy.deepcopy(result['gate_scores']),
                         'memory_bias':copy.deepcopy(result['memory_bias'])})
        return result
    r.process.step=spy
    try:out=r.accept(vector,900000+index)
    finally:del r.process.step
    return {'from':out['from_zone'],'to':out['to_zone'],
            'gates':[step['gate'] for step in out['steps']],
            'terminal':(out['reading']['terminal_entity'] or {}).get('name'),
            'first_step_gate_scores':observed[0]['gate_scores'],
            'first_step_memory_bias':observed[0]['memory_bias']}

def measure(readers,probes):
    summaries={}
    for name,r in readers.items():
        m=r.process.memory.read_memory_bias()
        summaries[name]={'zone':r.process.current_zone,'process_steps':r.process.step_count,
                         'memory_events':len(r.process.memory.events),'admitted_source_events':source_events(r),
                         'memory_bias':m.bias_vector,'hysteresis':m.hysteresis_tension,
                         'state_digest':digest(snapshot_reader(r))}
    source_bias=summaries['archive']['memory_bias'];shuffled_bias=summaries['archive_shuffled']['memory_bias']
    active=summaries['active']['memory_bias'];erased=summaries['active_memory_erased']['memory_bias']
    probes_out=[]
    for i,v in enumerate(probes):
        intact=fork_probe(readers['active'],v,i)
        no_mem=fork_probe(readers['active'],v,i,True)
        a={x['gate']:x['score'] for x in intact['first_step_gate_scores']}
        b={x['gate']:x['score'] for x in no_mem['first_step_gate_scores']}
        common=set(a)&set(b)
        probes_out.append({'probe':i,'intact':intact,'memory_erased_at_probe':no_mem,
            'route_differs':intact['to']!=no_mem['to'] or intact['gates']!=no_mem['gates'],
            'max_common_gate_score_delta':max((abs(a[k]-b[k]) for k in common),default=None)})
    return {'arms':summaries,'archive_vs_shuffled_bias_distance':distance(source_bias,shuffled_bias),
            'active_vs_initially_erased_bias_distance':distance(active,erased),
            'same_state_probe_route_differences':sum(x['route_differs'] for x in probes_out),
            'same_state_probe_count':len(probes_out),'probes':probes_out}

def initialise(args):
    readers,meta=bootstrap(args.archive,args.active,args.interval_seconds)
    args.out.mkdir(parents=True,exist_ok=True)
    sha=write_checkpoint(args.out/'CHECKPOINT.json',readers,meta)
    (args.out/'MEASUREMENT.json').write_text(json.dumps({'checkpoint_sha256':sha,'metrics':meta['initial_metrics']},indent=2)+'\n')
    print(json.dumps({'checkpoint_sha256':sha,'ticks':0,
                      'active_source_events':source_events(readers['active']),
                      'probe_route_differences':meta['initial_metrics']['same_state_probe_route_differences']}),flush=True)

def resume(args):
    readers,meta,parent_sha=read_checkpoint(args.previous)
    if set(readers)!=set(ARMS) or meta['interval_seconds']!=args.interval_seconds:
        raise ValueError('arm set or tick interval mismatch')
    if digest(meta['probe_vectors'])!=meta['probe_digest']:
        raise ValueError('probe integrity mismatch')
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/'JOURNAL.jsonl').open('w') as journal:
        for _ in range(args.ticks):
            due=meta['last_tick_unix']+meta['interval_seconds']
            while time.time()<due:time.sleep(min(30,max(0,due-time.time())))
            transitions={name:readers[name].silent(1)[0] for name in ARMS}
            now=time.time();meta['completed_ticks']+=1;meta['checkpoint_sequence']+=1
            meta['last_tick_unix']=now;meta['last_tick_utc']=stamp()
            meta['elapsed_seconds']=now-meta['started_unix']
            meta['last_transitions']={name:{'from':x['from_zone'],'to':x['to_zone'],'gate':x['gate']}
                                     for name,x in transitions.items()}
            sha=write_checkpoint(args.out/'CHECKPOINT.json',readers,meta)
            event={'tick':meta['completed_ticks'],'utc':meta['last_tick_utc'],
                   'elapsed_seconds':meta['elapsed_seconds'],'checkpoint_sha256':sha,
                   'parent_checkpoint_sha256':parent_sha,
                   'source_event_counts':{name:source_events(r) for name,r in readers.items()},
                   'transitions':meta['last_transitions']}
            journal.write(json.dumps(event,sort_keys=True)+'\n');journal.flush();os.fsync(journal.fileno())
            parent_sha=sha
            print('tick='+str(meta['completed_ticks'])+' elapsed_seconds='+str(round(meta['elapsed_seconds'],2)),flush=True)
    metrics=measure(readers,meta['probe_vectors'])
    (args.out/'MEASUREMENT.json').write_text(json.dumps({'checkpoint_sha256':parent_sha,'metrics':metrics},indent=2)+'\n')

def main():
    p=argparse.ArgumentParser();subs=p.add_subparsers(dest='mode',required=True)
    b=subs.add_parser('bootstrap');b.add_argument('--archive',type=Path,required=True)
    b.add_argument('--active',type=Path,required=True);b.add_argument('--out',type=Path,required=True)
    b.add_argument('--interval-seconds',type=float,default=60)
    a=subs.add_parser('resume');a.add_argument('--previous',type=Path,required=True)
    a.add_argument('--out',type=Path,required=True);a.add_argument('--ticks',type=int,default=10)
    a.add_argument('--interval-seconds',type=float,default=60)
    args=p.parse_args()
    if args.interval_seconds<=0 or (args.mode=='resume' and args.ticks<1):raise ValueError('positive interval and ticks required')
    initialise(args) if args.mode=='bootstrap' else resume(args)

if __name__=='__main__':main()
