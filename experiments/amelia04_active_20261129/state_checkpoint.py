"""Versioned full-state checkpoints for the 0.4 experimental encounter reader.

No pickle or source replay is used to load a checkpoint. This wraps the P3.16
research port; it does not read or change the Android tablet's memory.
"""
import copy
import hashlib
import json
import os
from pathlib import Path
import tempfile

from reader import Reader
from receiver import EncounterMemory, EncounterProcess
from DynamicNumogram import CognitiveGovernor

SCHEMA='amelia04-encounter-reader-checkpoint-v1'
ROOT=Path(__file__).resolve().parents[2]
FILES=('FullNumogram.py','experiments/p316/DynamicNumogram.py',
       'experiments/amelia04_ingression_20261129/receiver.py',
       'experiments/amelia04_ingression_20261129/subdecadence.py',
       'experiments/amelia04_active_20261129/reader.py',
       'experiments/amelia04_active_20261129/acoustic_bridge.py',
       'experiments/amelia04_active_20261129/state_checkpoint.py',
       'experiments/amelia04_active_20261129/durable_silent_day.py',
       'experiments/pandemonium/pandemonium.py',
       'experiments/pandemonium/pandemonium-45.json')

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False,ensure_ascii=True)

def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()

def runtime_hashes():
    return {name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in FILES}

def snapshot_reader(reader):
    p=reader.process
    if type(reader)!=Reader or type(p)!=EncounterProcess or type(p.memory)!=EncounterMemory or type(p.governor)!=CognitiveGovernor:
        raise TypeError('checkpoint expects the experimental 0.4 Reader and its native classes')
    state={'reader':copy.deepcopy({k:v for k,v in vars(reader).items() if k!='process'}),
           'process':copy.deepcopy({k:v for k,v in vars(p).items() if k not in ('zones','memory','governor')}),
           'zones':[[int(k),copy.deepcopy(v)] for k,v in sorted(p.zones.items())],
           'memory':copy.deepcopy(vars(p.memory)),'governor':copy.deepcopy(vars(p.governor))}
    canonical(state)
    return state

def restore_reader(state):
    state=copy.deepcopy(state)
    if set(state)!={'reader','process','zones','memory','governor'}:
        raise ValueError('invalid reader state fields')
    r=Reader()
    if set(state['reader'])!=set(vars(r))-{ 'process' }:
        raise ValueError('incompatible reader fields')
    p=EncounterProcess()
    if set(state['process'])!=set(vars(p))-{ 'zones','memory','governor' }:
        raise ValueError('incompatible process fields')
    if set(state['memory'])!=set(vars(p.memory)) or set(state['governor'])!=set(vars(p.governor)):
        raise ValueError('incompatible memory or governor fields')
    if [x[0] for x in state['zones']]!=list(range(10)):
        raise ValueError('invalid zone keys')
    p.__dict__.clear();p.__dict__.update(state['process'])
    p.zones={int(k):v for k,v in state['zones']}
    p.memory=EncounterMemory();p.memory.__dict__.clear();p.memory.__dict__.update(state['memory'])
    p.governor=CognitiveGovernor();p.governor.__dict__.clear();p.governor.__dict__.update(state['governor'])
    r.__dict__.clear();r.__dict__.update(state['reader']);r.process=p
    if canonical(snapshot_reader(r))!=canonical(state):
        raise ValueError('checkpoint restore did not reproduce complete state')
    return r

def make_checkpoint(readers,metadata):
    payload={'schema':SCHEMA,'runtime_hashes':runtime_hashes(),
             'readers':{name:snapshot_reader(r) for name,r in sorted(readers.items())},
             'metadata':copy.deepcopy(metadata)}
    return {'payload':payload,'sha256':digest(payload)}

def decode_checkpoint(record):
    if set(record)!={'payload','sha256'} or digest(record['payload'])!=record['sha256']:
        raise ValueError('checkpoint digest mismatch')
    p=record['payload']
    if set(p)!={'schema','runtime_hashes','readers','metadata'} or p['schema']!=SCHEMA:
        raise ValueError('checkpoint schema mismatch')
    if p['runtime_hashes']!=runtime_hashes():
        raise ValueError('runtime files differ from checkpoint; refuse silent migration')
    return {name:restore_reader(s) for name,s in p['readers'].items()},copy.deepcopy(p['metadata'])

def write_checkpoint(path,readers,metadata):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    record=make_checkpoint(readers,metadata)
    fd,tmp=tempfile.mkstemp(prefix='.'+path.name+'.',dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f:
            f.write(canonical(record)+'\n');f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
        dfd=os.open(path.parent,os.O_RDONLY)
        try:os.fsync(dfd)
        finally:os.close(dfd)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return record['sha256']

def read_checkpoint(path):
    with Path(path).open(encoding='utf-8') as f:record=json.load(f)
    readers,metadata=decode_checkpoint(record)
    return readers,metadata,record['sha256']
