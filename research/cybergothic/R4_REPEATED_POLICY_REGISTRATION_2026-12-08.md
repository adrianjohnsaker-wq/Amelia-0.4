# R4 repeated-policy by dangerous-opcode intervention

Registration before the 300-seed outcome cohort, 8 December 2026.

## Question and interpretation
Does availability of dangerous instructions contribute to the survival difference between the original productive-slide and productive-jump R4 policies? This supplements, rather than replaces, the completed single-action factorial. Suppression affects the selected target's complete opcode effects, including any energy, mutation, peer or heat effects; it does not identify heat as the mediator. This is the archived hybrid ecology, not a tablet trial or a fully independent implementation.

## Design fixed before outcome cohort
Create 300 independent roots using integer seeds 185100001–185100300, all of them. Retain the first encounter satisfying the original R4 donor-experience, four-digit payload, capacity, and positive donor uptake screening criteria; record nonqualifying populations without replacement. Fork the same pre-delivery world into four branches, run the original productive-slide and productive-jump R4 policies with target danger opcodes either normally available or suppressed, for 24 simulated units. Suppression intercepts only the recipient target's executed overclock, shrapnel and catastrophe operations, not opcodes already blocked by the original slide policy or other agents' execution. Other activities, including foraging, retain their policy-specific original behavior. Record survival, relevant opcode opportunities, fork identity, environmental tapes and end-state/event digests. Branches must have identical exogenous environment tapes; internal paths and random draws may differ as an effect of policy and instruction execution. Population is the unit of analysis and each eligible population supplies all four observations.

## Estimand and fixed analysis
The sole primary contrast is the difference in percentage-point survival gaps:
(slide normal − jump normal) − (slide suppressed − jump suppressed).
Compute it over eligible paired populations. Resample eligible population rows as clusters 20,000 times with Python random.Random('r4-policy-hazard-v1-2026-12-08'); percentile interval is positions int(.025*B) and int(.975*B)-1, and the two-sided p-value is min(1, 2*(min(count(bootstrap<=0), count(bootstrap>=0))+1)/(B+1)). Use alpha 0.05 for this one primary test. Count one eligible unit once; no post-outcome exclusion. The normal and suppressed slide–jump gaps, the suppression effects within each policy and the opportunity counts are descriptive/exploratory; they are not separately confirmed. A nonsignificant interaction is inconclusive about the absence of an effect, and no formal power claim is made.

## Development and provenance
This design was motivated by the existing R4 observations and by the completed single-action 2×2 results; it is not blind to those results. Four separate development seeds 185199901–185199904 were run before registration; all four were eligible, showed some target dangerous-opcode opportunities, and reproduced byte-for-byte on an independent same-code rerun. Their outcomes were inspected for feasibility and are not included in the registered 300 seeds. The outcome cohort has not yet run at time of registration. The intervention is an additional experiment, not a reclassification of R4's original findings. This GitHub record is not an RFC 3161 timestamp.

## Code fingerprints (SHA-256)
- experiment.py: 60a25497f52ae3e6335cc9fd3c107c1c73b717d57eaf23c27379dd03e09c13d3
- run_policy.py: ce1efd737aa7dd14d33be26c0c6eff0f5852a3598c4b51b8b4f144791af5ecd6
- analyse_policy.py: 261da9bbe764470e752532a01557edb2ace3f7bcd88ff76aaa542116928d6dce
- Imported F and archived engine are included in the sealed execution package; their exact bytes will be listed alongside the results.

### experiment.py

```python
"""R4 slide/jump by target-danger-opcode suppression, in the archived ecology."""
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'cybergothic_r4_factorial'))
import r4_factorial as F
D = F.D


class HazardRuntime(D.ContextRuntime):
    def __init__(self, *args, **kwargs):
        self.suppress_danger = False
        self.dangerous_opportunities = []
        super().__init__(*args, **kwargs)

    def execute(self, agent, op, operand):
        # A blocked payload is already a no-op under the original slide rule.
        # Do not count the interpreter's non-executed opcode as an exposure.
        if agent.ident == self.target and self._nop_id != agent.ident and op in F.DANGEROUS:
            self.dangerous_opportunities.append({'time':self.world.now-self.start,
                                                 'opcode':op,'suppressed':self.suppress_danger})
            if self.suppress_danger:
                self.world.emit('r4_target_danger_suppressed',agent=agent.ident,zone=agent.zone,
                                opcode=op,operand=operand)
                return
        return super().execute(agent,op,operand)


def run_seed(seed):
    world, encounter, alternatives, provenance, exclusions = F.first_qualifying_encounter(seed)
    if world is None:
        return {'seed':seed,'eligible':False,'reason':'no_qualifying_delivery','exclusions':exclusions}
    initial = F.digest(world.snapshot())
    outputs = {}
    for policy in ('slide','jump'):
        for suppressed in (False,True):
            assert F.digest(world.snapshot())==initial
            old=D.ContextRuntime
            try:
                D.ContextRuntime=HazardRuntime
                clone,runtime=D.prepare_branch(world,encounter,alternatives,
                  provenance['productive_zone'],'productive_'+policy)
            finally:
                D.ContextRuntime=old
            runtime.suppress_danger=suppressed
            clone.advance(until_time=encounter.time+24.)
            opportunities=runtime.dangerous_opportunities
            assert all(o['suppressed']==suppressed for o in opportunities)
            key=policy+('_suppressed' if suppressed else '_normal')
            outputs[key]={'survived_24':runtime.target in clone.agents,'death':runtime.death,
                          'dangerous_opportunities':opportunities,
                          'dangerous_executed':0 if suppressed else len(opportunities),
                          'dangerous_suppressed':len(opportunities) if suppressed else 0,
                          'target_actions':len(runtime.actions),'environment':runtime.environment,
                          'event_sha256':F.digest(clone.log),'state_sha256':F.digest(clone.snapshot())}
    tapes=[x['environment'] for x in outputs.values()]
    if any(t!=tapes[0] for t in tapes):raise AssertionError('environment tapes differ')
    return {'seed':seed,'eligible':True,'fork_sha256':initial,'encounter_time':encounter.time,
            'target':encounter.recipient,'header':provenance['productive_zone'],
            'exclusions':exclusions,'outcomes':outputs}
```

### run_policy.py

```python
"""Run disjoint development or preregistered R4 policy-interaction cohorts."""
import argparse
import json
import os
import tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
import experiment

DEVELOPMENT=(185199901,4)
REGISTERED=(185100001,300)


def run_one(seed, output):
    path=Path(output)/f'seed_{seed}.json'
    if path.exists():
        row=json.loads(path.read_text())
        if row['seed']!=seed:raise ValueError('wrong saved seed')
    else:
        row=experiment.run_seed(seed)
        data=(json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
        fd,temp=tempfile.mkstemp(prefix=path.name+'.',dir=path.parent)
        try:
            with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
            os.replace(temp,path)
        finally:
            if os.path.exists(temp):os.unlink(temp)
    return {'seed':seed,'eligible':row['eligible']}


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);ap.add_argument('--workers',type=int,default=4)
    x=ap.add_mutually_exclusive_group(required=True);x.add_argument('--development-only',action='store_true');x.add_argument('--registered-cohort',action='store_true')
    a=ap.parse_args();first,count=DEVELOPMENT if a.development_only else REGISTERED;a.output.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(max_workers=a.workers) as pool:
        jobs=[pool.submit(run_one,s,a.output) for s in range(first,first+count)]
        for i,f in enumerate(as_completed(jobs),1):print(json.dumps({'completed':i,'total':count,**f.result()}),flush=True)


if __name__=='__main__':main()
```

### analyse_policy.py

```python
"""Pre-outcome analysis of the R4 policy-by-hazard interaction."""
import argparse
import json
import random
from pathlib import Path

FIRST,COUNT,B=185100001,300,20000
LABEL='r4-policy-hazard-v1-2026-12-08'
ARMS=('slide_normal','jump_normal','slide_suppressed','jump_suppressed')


def analyse(rows):
    if len(rows)!=COUNT or {r['seed'] for r in rows}!=set(range(FIRST,FIRST+COUNT)):
        raise ValueError('cohort incomplete, duplicated or unexpected')
    elig=[r for r in sorted(rows,key=lambda x:x['seed']) if r['eligible']]
    n=len(elig)
    if n==0:raise ValueError('no eligible encounters')
    totals={a:sum(r['outcomes'][a]['survived_24'] for r in elig) for a in ARMS}
    vals={k:[] for k in ('interaction','slide_jump_normal','slide_jump_suppressed','slide_suppression','jump_suppression')}
    for r in elig:
        d={a:int(r['outcomes'][a]['survived_24']) for a in ARMS}
        vals['interaction'].append((d['slide_normal']-d['jump_normal'])-(d['slide_suppressed']-d['jump_suppressed']))
        vals['slide_jump_normal'].append(d['slide_normal']-d['jump_normal'])
        vals['slide_jump_suppressed'].append(d['slide_suppressed']-d['jump_suppressed'])
        vals['slide_suppression'].append(d['slide_suppressed']-d['slide_normal'])
        vals['jump_suppression'].append(d['jump_suppressed']-d['jump_normal'])
    rng=random.Random(LABEL);boot={k:[] for k in vals}
    for _ in range(B):
        ix=[rng.randrange(n) for _ in range(n)]
        for k,v in vals.items():boot[k].append(100*sum(v[i] for i in ix)/n)
    contrasts={}
    for k,v in vals.items():
        x=sorted(boot[k]);tail=min(sum(z<=0 for z in x),sum(z>=0 for z in x))
        contrasts[k]={'mean_pp':100*sum(v)/n,'interval95_pp':[x[int(.025*B)],x[int(.975*B)-1]],
                      'p_two_sided':min(1.,2*(tail+1)/(B+1))}
    opportunity_counts={a:sum(len(r['outcomes'][a]['dangerous_opportunities']) for r in elig) for a in ARMS}
    return {'screened':COUNT,'eligible':n,'survivor_counts':totals,'dangerous_opportunities':opportunity_counts,
            'contrasts':contrasts,'primary':'interaction','resamples':B,'bootstrap_seed':LABEL}


def main():
    p=argparse.ArgumentParser();p.add_argument('--results',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();r=analyse([json.loads((a.results/f'seed_{s}.json').read_text()) for s in range(FIRST,FIRST+COUNT)])
    a.output.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n');print(json.dumps(r,sort_keys=True,indent=2))


if __name__=='__main__':main()
```
