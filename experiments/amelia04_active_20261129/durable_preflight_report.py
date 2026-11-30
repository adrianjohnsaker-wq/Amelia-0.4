"""Summarize a short elapsed-time cold-restart engineering validation."""
import argparse
import json
from pathlib import Path
from state_checkpoint import read_checkpoint

p=argparse.ArgumentParser();p.add_argument('--before',required=True,type=Path)
p.add_argument('--after',required=True,type=Path);p.add_argument('--measurement',required=True,type=Path)
p.add_argument('--out',required=True,type=Path);a=p.parse_args()
before,bmeta,bhash=read_checkpoint(a.before)
after,meta,ahash=read_checkpoint(a.after)
result=json.loads(a.measurement.read_text())['metrics']
checks={'initial_active_source_events':len([e for e in before['active'].process.memory.events if any(d.get('applied') for d in e.get('encounters',[]))]),
        'restored_active_source_events':result['arms']['active']['admitted_source_events'],
        'initial_archive_source_events':len([e for e in before['archive'].process.memory.events if any(d.get('applied') for d in e.get('encounters',[]))]),
        'restored_archive_source_events':result['arms']['archive']['admitted_source_events'],
        'source_history_replays_after_checkpoint':meta['source_history_replays_after_checkpoint'],
        'completed_silent_steps':meta['completed_ticks'],'elapsed_seconds':meta['elapsed_seconds'],
        'active_vs_erased_memory_bias_distance':result['active_vs_initially_erased_bias_distance'],
        'same_state_probe_count':result['same_state_probe_count'],
        'same_state_route_differences':result['same_state_probe_route_differences'],
        'max_common_gate_score_delta':max(x['max_common_gate_score_delta'] or 0 for x in result['probes']),
        'before_checkpoint_sha256':bhash,'after_checkpoint_sha256':ahash,
        'scope':'short elapsed research-port restart check, not the 24-hour outcome or the live tablet'}
assert checks['initial_active_source_events']==checks['restored_active_source_events']==24
assert checks['initial_archive_source_events']==checks['restored_archive_source_events']==120
assert checks['completed_silent_steps']==5 and checks['elapsed_seconds']>=5
assert checks['source_history_replays_after_checkpoint']==0
a.out.write_text(json.dumps(checks,indent=2,sort_keys=True)+'\n')
print(json.dumps(checks,indent=2,sort_keys=True))
