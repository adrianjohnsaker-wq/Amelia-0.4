"""Check the preregistered intervention-diversity gate on four development cases."""
import collections
import json
import sys
from pathlib import Path
from audit_matched import audit

folder=Path(sys.argv[1]);checked=audit(folder)
if checked['completed']!=4:raise ValueError('expected four complete development sessions')
counts=collections.Counter()
for line in (folder/'journal.jsonl').open():
    e=json.loads(line)
    if e['kind']!='forecast_lock':continue
    lock=e['data']['payload'];counts['turns']+=1
    counts['pulses']+=lock['action'].startswith('pulse')
    counts['directional']+=not lock['action'].startswith('pulse')
    for arm in ('linguistic','history_maze','fixed','no_mesh'):
        counts[arm+'_different']+=lock['reader_proposals'][arm]!=lock['action']
passed=(counts['pulses']>0 and counts['directional']>0 and
        counts['linguistic_different']/counts['turns']>=.05 and
        counts['history_maze_different']/counts['turns']>=.05)
result={'status':'PASS' if passed else 'FAIL','counts':dict(counts),
        'definition':'At least one pulse and one directional action, plus >=5% proposal disagreement with each of linguistic and history/maze.',
        'scope':'Development check on shared histories; not comparative active-policy performance.'}
(folder/'NONDEGENERACY.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2,sort_keys=True))
if not passed:sys.exit(1)
