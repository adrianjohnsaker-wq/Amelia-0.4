"""Verify three distinct GitHub jobs carried one complete memory state."""
import argparse
import json
from pathlib import Path
from durable_silent_day import ARMS,source_events
from state_checkpoint import canonical,read_checkpoint,snapshot_reader

p=argparse.ArgumentParser();p.add_argument('--initial',type=Path,required=True)
p.add_argument('--final',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
first,first_meta,first_sha=read_checkpoint(a.initial)
last,last_meta,last_sha=read_checkpoint(a.final)
if first_meta['completed_ticks']!=0 or last_meta['completed_ticks']!=5:raise ValueError('expected 0 and 5 steps')
if last_meta['source_history_replays_after_checkpoint']!=0:raise ValueError('unexpected source replay')
if last_meta['elapsed_seconds']<5:raise ValueError('elapsed time too short')
for name in ARMS:
    first[name].silent(5)
    if canonical(snapshot_reader(first[name]))!=canonical(snapshot_reader(last[name])):
        raise ValueError('cross-job state mismatch: '+name)
if source_events(last['active'])!=24 or source_events(last['archive'])!=120:
    raise ValueError('source event records not retained')
result={'status':'passed','initial_sha256':first_sha,'final_sha256':last_sha,
        'completed_silent_steps':last_meta['completed_ticks'],'elapsed_seconds':last_meta['elapsed_seconds'],
        'source_history_replays_after_checkpoint':0,'active_source_events_retained':24,
        'archive_source_events_retained':120,'arms_verified':list(ARMS),
        'scope':'Three separate GitHub Actions jobs; short engineering check; not the 24-hour result.'}
a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2,sort_keys=True))
