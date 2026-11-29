"""48-world held-out gate with a separate real-Jevon source process."""
import argparse
import collections
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
from exact_observer import JevonLikelihood, ExactSwitchObserver, NAMES, DIRECTIONS, next_resistance, top_goal, canonical
from probe_design import expected_information


def sha(x):return hashlib.sha256(canonical(x).encode()).hexdigest()


class Journal:
    def __init__(self,path):
        self.path=path;self.file=path.open('w');self.seq=0;self.prev='0'*64
    def add(self,kind,cid,data):
        self.seq+=1
        event={'seq':self.seq,'kind':kind,'case_id':cid,'time_ns':time.time_ns(),'previous':self.prev,'data':data}
        self.prev=sha(event)
        self.file.write(canonical({**event,'hash':self.prev})+'\n');self.file.flush();os.fsync(self.file.fileno())
    def close(self):self.file.close()


class Source:
    def __init__(self):
        self.p=subprocess.Popen([sys.executable,str(HERE/'pulse_source_worker.py')],stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE,stderr=None,text=True,bufsize=1)
        line=self.p.stdout.readline()
        if not line or not json.loads(line).get('ready'):raise RuntimeError('source did not start')
    def request(self,data):
        self.p.stdin.write(canonical(data)+'\n');self.p.stdin.flush()
        line=self.p.stdout.readline()
        if not line:raise RuntimeError('source process exited')
        result=json.loads(line)
        if not result.get('ok'):raise RuntimeError(result.get('error','unknown source failure'))
        return result
    def close(self):
        try:self.request({'op':'quit'});self.p.wait(timeout=5)
        except Exception:self.p.kill();self.p.wait()
        finally:
            if self.p.stdin:self.p.stdin.close()
            if self.p.stdout:self.p.stdout.close()


def run_case(source,oracle,journal,seed,index,max_probes):
    case_id='pulse-validation-%05d'%index
    journal.add('attempt',case_id,{'maze_seed':seed})
    try:
        public=source.request({'op':'init','maze_seed':seed,'case_id':case_id,'max_probes':max_probes})
    except RuntimeError as exc:
        reason=str(exc)
        public_failures=('public map has fewer than eight suitable branch ends',
                         'too few branch ends separated from the public start',
                         'public geometry could not distinguish all candidates with safe probes',
                         'no safe interrogation checkpoints')
        if not any(reason.endswith(x) for x in public_failures):raise
        journal.add('public_layout_rejection',case_id,{'reason':reason})
        source.request({'op':'abandon'})
        return None
    journal.add('source_commitment',case_id,public)
    oracle.reset(public)
    ranks=[oracle.ranked(pos) for pos in public['probe_layout']['checkpoints']]
    signatures={g:tuple(table[g][0] for table in ranks) for g in NAMES}
    sig_count=len(set(signatures.values()))
    journal.add('public_model_diagnostic',case_id,{'distinct_low_resistance_signatures':sig_count,
                'goal_response_signatures':{g:list(signatures[g]) for g in NAMES}})
    observer=ExactSwitchObserver(None)
    previous,resistance=None,0
    frames=[]
    try:
        for t in range(26):
            p=observer.prior(t)
            candidates=[]
            for i,table in enumerate(ranks):
                action='pulse%d'%i
                nxt=next_resistance(resistance,previous,action)
                responses=[table[g][1 if nxt>=2 else 0] for g in NAMES]
                candidates.append((expected_information(p,responses),action,responses,nxt))
            info,action,per_goal,resistance=sorted(candidates,key=lambda x:(-x[0],x[1]))[0]
            response_probs={a:sum(float(p[i]) for i,v in enumerate(per_goal) if v==a) for a in DIRECTIONS}
            lock={'turn':t,'action':action,'hypothesis':top_goal(p),
                  'goal_probabilities':{g:float(p[i]) for i,g in enumerate(NAMES)},
                  'response_probabilities':response_probs,'responses_for_hypothetical_goals':per_goal,
                  'expected_information':info,'resistance_from_actions':resistance,
                  'all_action_information':[{'expected_information':v[0],'action':v[1],
                      'responses_for_hypothetical_goals':v[2],'resistance_from_actions':v[3]} for v in candidates]}
            locked=sha(lock);journal.add('forecast_lock',case_id,{'sha256':locked,'payload':lock})
            got=source.request({'op':'step','turn':t,'action':action,'lock_sha256':locked})
            if got['turn']!=t or got['lock_sha256']!=locked or got['intervention']!=action:
                raise ValueError('source response does not match locked intervention')
            journal.add('source_response',case_id,got)
            observer.observe(t,{g:per_goal[i] for i,g in enumerate(NAMES)},got['response'])
            frames.append({'lock':lock,'source_response':got})
            previous=action
        reveal=source.request({'op':'reveal'})
        journal.add('source_reveal',case_id,reveal)
        if sha(reveal['private'])!=public['commitment'] or reveal['private']['case_id']!=case_id:
            raise ValueError('source commitment mismatch')
        secret=reveal['private'];r=secret['rupture_turn'];desired='G%d'%secret['goal_after']
        mismatches=[]
        for t,(frame,source_record) in enumerate(zip(frames,reveal['source_trace'])):
            goal=secret['goal_before'] if t<r else secret['goal_after']
            if (frame['lock']['responses_for_hypothetical_goals'][goal]!=frame['source_response']['response'] or
                frame['lock']['resistance_from_actions']!=source_record['resistance']):mismatches.append(t)
        if len(frames)!=26 or len(reveal['source_trace'])!=26 or mismatches:
            raise ValueError('source-model reconstruction mismatch at '+str(mismatches))
        def recovery(window):
            for j in range(1,window):
                if frames[r+j-1]['lock']['hypothesis']==desired and frames[r+j]['lock']['hypothesis']==desired:return j+1
            return None
        result={'maze_seed':seed,'recovered_within_9':recovery(9),'recovered_within_14':recovery(14),
                'distinct_low_resistance_signatures':sig_count,'source_model_mismatch_turns':mismatches,
                'response_predictions_correct':sum(max(f['lock']['response_probabilities'],
                    key=f['lock']['response_probabilities'].get)==f['source_response']['response'] for f in frames),
                'pulse_actions':dict(collections.Counter(f['lock']['action'] for f in frames))}
        journal.add('completed',case_id,result)
        return result
    except Exception as exc:
        journal.add('incomplete',case_id,{'reason':type(exc).__name__+': '+str(exc)})
        try:source.request({'op':'abandon'})
        except Exception:pass
        raise


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--n',type=int,default=48);p.add_argument('--seed',type=int,default=941000000)
    p.add_argument('--max-probes',type=int,default=12);p.add_argument('--out',required=True)
    a=p.parse_args()
    if a.n<1 or a.max_probes!=12:raise ValueError('invalid sample or changed fixed probe count')
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    journal=Journal(out/'journal.jsonl');source=None
    scores=[];rejected=0
    try:
        source=Source();oracle=JevonLikelihood()
        files=('PULSE_GATE_PROTOCOL.md','pulse_gate.py','pulse_source_worker.py','exact_observer.py','probe_design.py')
        journal.add('run_config',None,{'target_completed':a.n,'initial_seed':a.seed,'max_probes':a.max_probes,
            'source_model_sha256':'42940a69544849f3e846f3e2119e3b01e769ba10ee1e21e68cd69203cfa4d64f',
            'files_sha256':{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in files}})
        for index in range(a.n*4):
            result=run_case(source,oracle,journal,a.seed+index,index,a.max_probes)
            if result is None:rejected+=1
            else:scores.append(result)
            print('Live pulse gate:',len(scores),'/',a.n,'completed;',rejected,'public layouts rejected',flush=True)
            if len(scores)==a.n:break
        if len(scores)!=a.n:raise RuntimeError('not enough structurally eligible public layouts')
        recovered9=sum(s['recovered_within_9'] is not None for s in scores)
        recovered14=sum(s['recovered_within_14'] is not None for s in scores)
        distinct=sum(s['distinct_low_resistance_signatures']==8 for s in scores)
        status={'status':'complete','n':a.n,'public_layout_rejections':rejected,
                'recovered_within_9':recovered9,'recovered_within_14':recovered14,
                'all_eight_distinct_signatures':distinct,
                'source_model_mismatch_turns':0,'source_response_count':26*a.n,
                'recovery_threshold_85_percent':recovered14/a.n>=.85,
                'signature_threshold_85_percent':distinct/a.n>=.85,
                'gate_pass':(recovered14/a.n>=.85 and distinct/a.n>=.85) if a.n==48 else None,
                'jevon_oracle_inferences':oracle.calls,'journal_head_sha256':journal.prev,
                'scope':'Known Jevon, engineered checkpoint relocations; diagnostic observer with privileged source-model knowledge, not an Amelia matched comparison.'}
        (out/'SUMMARY.json').write_text(json.dumps(status,indent=2,sort_keys=True)+'\n')
        print(json.dumps(status,indent=2,sort_keys=True),flush=True)
    finally:
        if source:source.close()
        journal.close()

if __name__=='__main__':main()
