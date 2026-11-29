"""Re-score stored Jevon likelihoods, including the ninth observed response."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
from exact_observer import archived_calibration, score

p=argparse.ArgumentParser()
p.add_argument('--cases',required=True)
p.add_argument('--archive',required=True)
p.add_argument('--out',required=True)
a=p.parse_args()
cases={c['public']['case_id']:c for c in archived_calibration(a.archive)}
records=[json.loads(s) for s in Path(a.cases).read_text().splitlines()]
if len(records)!=48 or len(cases)!=48:
    raise ValueError('expected all 48 completed calibration sessions')
results=[]
for r in records:
    cid=r['score']['case_id']
    s=score(cases[cid],r['predictions'])
    if s['source_replay_mismatch_turns']:
        raise ValueError('source replay mismatch')
    if s['recovered_within_9']!=r['score']['recovered_within_9']:
        raise ValueError('the correction unexpectedly changed forecast recovery')
    results.append(s)
out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
(out/'case_results.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in results))
summary={'source_case_results_sha256':hashlib.sha256(Path(a.cases).read_bytes()).hexdigest(),
         'correction':'Count possible goals after the ninth observed source response, including the final archived turn; recovery forecasts are unchanged.',
         'cases':len(results), 'two_consecutive_recovered_within_9':sum(r['recovered_within_9'] for r in results),
         'remaining_goal_counts_after_nine_responses':dict(collections.Counter(str(r['remaining_goals_at_post_window']) for r in results)),
         'source_replay_mismatch_turns':sum(len(r['source_replay_mismatch_turns']) for r in results),
         'gate_85_percent':sum(r['recovered_within_9'] for r in results)>=41}
(out/'SUMMARY.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
print(json.dumps(summary,indent=2,sort_keys=True))
