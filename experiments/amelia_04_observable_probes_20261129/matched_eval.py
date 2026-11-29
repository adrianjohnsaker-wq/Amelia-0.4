"""Prospective matched-history Amelia 0.4 interaction evaluation.

The source sees Amelia's chosen intervention. Every reader forecasts that same
interaction and an alternative intervention on a cloned source state. Reader
proposals are logged, not run as separate independent policy trajectories.
"""
import argparse
import collections
import copy
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
from pulse_gate import Journal,sha
from exact_observer import NAMES,next_resistance,canonical
from matched_models import (MazeModel,ChangePointReader,LEARNED,MATCHED,START_ZONES,new_context,
    goal_belief,choose,eligible_actions,response_distribution,update_context,update_filter)
from adaptive_mesh import receive


class MatchedSource:
    def __init__(self):
        self.p=subprocess.Popen([sys.executable,str(HERE/'matched_source_worker.py')],stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,stderr=None,text=True,bufsize=1)
        line=self.p.stdout.readline()
        if not line or not json.loads(line).get('ready'):raise RuntimeError('matched source did not start')
    def request(self,req):
        self.p.stdin.write(canonical(req)+'\n');self.p.stdin.flush();line=self.p.stdout.readline()
        if not line:raise RuntimeError('matched source process exited')
        result=json.loads(line)
        if not result.get('ok'):raise RuntimeError(result.get('error','unknown source error'))
        return result
    def close(self):
        try:self.request({'op':'quit'});self.p.wait(timeout=5)
        except Exception:self.p.kill();self.p.wait()
        finally:
            if self.p.stdin:self.p.stdin.close()
            if self.p.stdout:self.p.stdout.close()


def argmax(p):return min(p,key=lambda k:(-p[k],k))


def state_digest(process):
    d={k:v for k,v in vars(process).items() if k not in ('governor','memory')}
    d['governor']=vars(process.governor);d['memory']=vars(process.memory)
    return sha(d)


def interaction(source,journal,fitted,seed,index):
    case_id='matched-evaluation-%05d'%index
    journal.add('attempt',case_id,{'maze_seed':seed})
    try:
        public=source.request({'op':'init','case_id':case_id,'maze_seed':seed,'max_probes':12})
    except RuntimeError as exc:
        reason=str(exc);known=('public map has fewer than eight suitable branch ends',
            'too few branch ends separated from the public start',
            'public geometry could not distinguish all candidates with safe probes',
            'no safe interrogation checkpoints')
        if not any(reason.endswith(x) for x in known):raise
        journal.add('public_layout_rejection',case_id,{'reason':reason});source.request({'op':'abandon'});return None
    journal.add('source_commitment',case_id,public)
    model=MazeModel(public['rows'],public['candidates']);filt=ChangePointReader(None)
    initial_zone=START_ZONES[index%len(START_ZONES)]
    ctx={arm:new_context(initial_zone,arm) for arm in MATCHED}
    state_hashes={arm:state_digest(ctx[arm]['process']) for arm in ('dynamic','fixed','no_mesh')}
    if len(set(state_hashes.values()))!=1:raise ValueError('Numogram arms have different initial states')
    journal.add('matched_initial_state',case_id,{'zone':initial_zone,'sha256_by_arm':state_hashes})
    position=tuple(public['start']);previous=None;resistance=0;history=[];frames=[]
    beta,noise=fitted['beta'],fitted['noise']
    try:
        for t in range(26):
            common=filt.prior(t);beliefs={};proposals={};scores={}
            for arm,c in ctx.items():
                beliefs[arm]=goal_belief(c,model,position,common,fitted)
                proposals[arm],scores[arm]=choose(c,model,public,position,beliefs[arm],beta,noise,resistance,previous)
            action=proposals['dynamic'];allowed=eligible_actions(model,public,position)
            options=[a for a in allowed if a!=action]
            if not options:raise ValueError('no matched alternative intervention')
            # A public schedule fixes the alternative before any source output.
            alternative=options[(seed+t)%len(options)]
            predictions={}
            for arm in MATCHED:
                prob=beliefs[arm];hypothesis=NAMES[int(prob.argmax())]
                predictions[arm]={'goal_probabilities':{g:float(prob[i]) for i,g in enumerate(NAMES)},
                    'hypothesis':hypothesis,'interpretation':'Current goal hypothesis %s at %s, confidence %.3f.'%
                        (hypothesis,model.candidates[hypothesis],float(prob.max())),
                    'response_probabilities':response_distribution(model,public,position,action,prob,beta,noise,resistance,previous),
                    'alternative_response_probabilities':response_distribution(model,public,position,alternative,prob,beta,noise,resistance,previous)}
            payload={'turn':t,'history_sha256':sha(history),'action':action,'alternative':alternative,
                     'matched_predictions':predictions,'reader_proposals':proposals,'proposal_scores':scores,
                     'dynamic_gain_before':ctx['dynamic']['gain'].value}
            locked=sha(payload);journal.add('forecast_lock',case_id,{'sha256':locked,'payload':payload})
            got=source.request({'op':'step','turn':t,'action':action,'alternative':alternative,'lock_sha256':locked})
            if (got['turn']!=t or got['lock_sha256']!=locked or got['actual']['intervention']!=action or
                got['alternative']['intervention']!=alternative or got['actual']['before']!=got['alternative']['before'] or
                tuple(got['actual']['before'])!=position):raise ValueError('matched source state or intervention mismatch')
            journal.add('source_responses',case_id,got)
            actual=got['actual'];response=actual['response']
            # Local contrasts start from the very same full pre-response process.
            fixed_local=receive(copy.deepcopy(ctx['dynamic']['process']),action,response,
                predictions['dynamic']['response_probabilities'],case_id+'-local',t,'fixed')
            no_mesh_local=receive(copy.deepcopy(ctx['dynamic']['process']),action,response,
                predictions['dynamic']['response_probabilities'],case_id+'-local',t,'no_mesh')
            traces={}
            for arm,c in ctx.items():
                traces[arm]=update_context(c,action,response,predictions[arm]['response_probabilities'],actual,case_id,t)
            new_resistance=next_resistance(resistance,previous,action)
            update_filter(filt,model,tuple(actual['after_intervention']),response,beta,noise,new_resistance,t)
            dynamic=traces['dynamic']['transition']['to_zone']
            processed={'turn':t,'traces':traces,'local_fixed':fixed_local,'local_no_mesh':no_mesh_local,
                'dynamic_vs_fixed_route_shift':dynamic!=fixed_local['transition']['to_zone'],
                'dynamic_vs_no_mesh_route_shift':dynamic!=no_mesh_local['transition']['to_zone']}
            journal.add('processed',case_id,processed)
            frames.append({'lock':payload,'source':got,'processed':processed})
            history.append(actual);position=tuple(actual['after']);previous=action;resistance=new_resistance
        reveal=source.request({'op':'reveal'});journal.add('source_reveal',case_id,reveal)
        if sha(reveal['private'])!=public['commitment'] or reveal['private']['case_id']!=case_id:
            raise ValueError('source commitment mismatch')
        if len(reveal['source_trace'])!=26:raise ValueError('incomplete source trace')
        journal.add('completed',case_id,{'turns':26,'commitment_verified':True})
        return {'public':public,'frames':frames,'reveal':reveal}
    except Exception as exc:
        journal.add('incomplete',case_id,{'reason':type(exc).__name__+': '+str(exc)})
        try:source.request({'op':'abandon'})
        except Exception:pass
        raise


def main():
    p=argparse.ArgumentParser();p.add_argument('--fitted',required=True);p.add_argument('--n',type=int,default=20)
    p.add_argument('--offset',type=int,default=0);p.add_argument('--out',required=True);a=p.parse_args()
    fitted_path=Path(a.fitted);fitted=json.loads(fitted_path.read_text())
    if set(fitted.get('arms',{}))!=set(LEARNED):raise ValueError('invalid frozen matched readers')
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    (out/'fitted_readers.json').write_bytes(fitted_path.read_bytes())
    journal=Journal(out/'journal.jsonl');source=None;completed=0;rejected=0
    try:
        names=('MATCHED_PROTOCOL.md','matched_eval.py','matched_source_worker.py','matched_models.py',
               'fit_readers.py','adaptive_mesh.py','probe_policy.py','probe_design.py','exact_observer.py',
               'audit_matched.py','analyse_matched.py')
        files=[HERE/name for name in names]+[REPO/'FullNumogram.py',
            REPO/'experiments/p316/DynamicNumogram.py',
            REPO/'experiments/amelia_05_nonstationary_20261129/readers.py',
            REPO/'experiments/jevon_interface_20261129/adapter.py',
            REPO/'experiments/jevon_interface_20261129/encoding.py',
            REPO/'experiments/jevon_interface_20261129/third_party/jevon/SOURCE_MANIFEST.json']
        journal.add('run_config',None,{'target_completed':a.n,'initial_offset':a.offset,
            'calibration_complete':fitted['calibration_complete'],
            'fitted_sha256':hashlib.sha256(fitted_path.read_bytes()).hexdigest(),
            'source_model_sha256':'42940a69544849f3e846f3e2119e3b01e769ba10ee1e21e68cd69203cfa4d64f',
            'github_sha':os.environ.get('GITHUB_SHA'),
            'files_sha256':{str(path.relative_to(REPO)):hashlib.sha256(path.read_bytes()).hexdigest() for path in files}})
        source=MatchedSource()
        for index in range(a.offset,a.offset+a.n*4):
            result=interaction(source,journal,fitted,950000000+index,index)
            if result is None:rejected+=1
            else:completed+=1
            print('Matched sessions:',completed,'/',a.n,'completed;',rejected,'public layouts rejected',flush=True)
            if completed==a.n:break
        if completed!=a.n:raise RuntimeError('not enough structurally eligible public layouts')
        status={'status':'complete','n':completed,'public_layout_rejections':rejected,
                'fitted_sha256':hashlib.sha256(fitted_path.read_bytes()).hexdigest(),'journal_head_sha256':journal.prev,
                'scope':'Same-history Amelia 0.4 research port with engineered Jevon checkpoint interventions'}
        (out/'STATUS.json').write_text(json.dumps(status,indent=2,sort_keys=True)+'\n')
        print(json.dumps(status,indent=2),flush=True)
    finally:
        if source:source.close()
        journal.close()

if __name__=='__main__':main()
