"""Fit matched representations on revealed calibration histories only.

No exact-observer counterfactual tables or source hidden fields enter the
on-line reader. Calibration labels are used only after session completion.
"""
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from matched_models import (MazeModel, ChangePointReader, LEARNED, NAMES, START_ZONES,
                            response_likelihood, response_distribution, next_resistance,
                            new_context, representation, goal_features, update_context, update_filter)


def read_gate_journal(path):
    cases=collections.defaultdict(lambda:{'observations':[]})
    with Path(path).open() as f:
        for line in f:
            e=json.loads(line);cid=e['case_id'];kind=e['kind']
            if cid is None:continue
            c=cases[cid]
            if kind=='source_commitment':c['public']=e['data']
            elif kind=='source_response':c['observations'].append(e['data'])
            elif kind=='source_reveal':c['private']=e['data']['private']
            elif kind=='completed':c['complete']=True
            # In particular, never read forecast_lock or model diagnostic tables.
    return [v for _,v in sorted(cases.items()) if v.get('complete')]


def fit_emission(cases):
    ready=[]
    for c in cases:
        model=MazeModel(c['public']['rows'],c['public']['candidates']);resistance=0;previous=None
        for t,obs in enumerate(c['observations']):
            action=obs['intervention'];resistance=next_resistance(resistance,previous,action);previous=action
            secret=c['private'];goal=secret['goal_before'] if t<secret['rupture_turn'] else secret['goal_after']
            ready.append((model,tuple(obs['after_intervention']),NAMES[goal],obs['response'],resistance))
    best=None
    for beta in (.25,.5,1.,2.,4.,8.):
        for noise in (.02,.05,.15,.30,.50):
            loss=0.0
            for model,position,goal,response,resistance in ready:
                p=response_likelihood(model,position,goal,beta,noise,resistance)[response]
                loss-=math.log(max(p,1e-12))
            if best is None or loss<best[0]:best=(loss,beta,noise)
    return {'beta':best[1],'noise':best[2],'calibration_log_loss':best[0]}


def fit(cases):
    result=fit_emission(cases)
    result.update({'feature_count':184,'representation_size':60,'calibration_complete':len(cases),
                   'classifier':'standardised L2 logistic regression C=0.3',
                   'reader_inputs':'public source history and map, excludes exact-source counterfactual tables',
                   'arms':{}})
    data={arm:{'x':[],'y':[]} for arm in LEARNED}
    for c in cases:
        public=c['public'];case_id=public['case_id']
        model=MazeModel(public['rows'],public['candidates']);filt=ChangePointReader(None)
        index=int(case_id.rsplit('-',1)[1]);zone=START_ZONES[index%len(START_ZONES)]
        contexts={arm:new_context(zone,arm) for arm in LEARNED}
        position=tuple(public['start']);previous=None;resistance=0;secret=c['private']
        for t,obs in enumerate(c['observations']):
            if tuple(obs['before'])!=position:raise ValueError('calibration source history is inconsistent')
            prior=filt.prior(t);true_goal=secret['goal_before'] if t<secret['rupture_turn'] else secret['goal_after']
            for arm,ctx in contexts.items():
                v=representation(ctx)
                for i in range(8):
                    data[arm]['x'].append(goal_features(model,position,prior,v,i))
                    data[arm]['y'].append(int(i==true_goal))
            action,response=obs['intervention'],obs['response']
            forecast=response_distribution(model,public,position,action,prior,result['beta'],result['noise'],resistance,previous)
            for ctx in contexts.values():update_context(ctx,action,response,forecast,obs,case_id,t)
            resistance=next_resistance(resistance,previous,action);previous=action
            update_filter(filt,model,tuple(obs['after_intervention']),response,result['beta'],result['noise'],resistance,t)
            position=tuple(obs['after'])
    for arm,record in data.items():
        scaler=StandardScaler().fit(record['x'])
        clf=LogisticRegression(C=.3,max_iter=1500,random_state=0).fit(scaler.transform(record['x']),record['y'])
        result['arms'][arm]={'mean':scaler.mean_.tolist(),'scale':scaler.scale_.tolist(),
                             'coef':clf.coef_[0].tolist(),'intercept':float(clf.intercept_[0])}
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--journal',required=True);p.add_argument('--out',required=True)
    p.add_argument('--expected',type=int,default=48);a=p.parse_args()
    if a.expected==48:
        from audit_pulse_gate import audit
        checked=audit(Path(a.journal).parent)
        gate=json.loads((Path(a.journal).parent/'SUMMARY.json').read_text())
        if checked['status']!='PASS' or checked['sessions']!=48 or gate.get('gate_pass') is not True:
            raise ValueError('48-world observability gate did not pass and cannot calibrate evaluation readers')
    cases=read_gate_journal(a.journal)
    if len(cases)!=a.expected or any(len(c['observations'])!=26 for c in cases):raise ValueError('incomplete calibration data')
    model=fit(cases);model['calibration_journal_sha256']=hashlib.sha256(Path(a.journal).read_bytes()).hexdigest()
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():raise FileExistsError(path)
    path.write_text(json.dumps(model,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
    print(json.dumps({k:v for k,v in model.items() if k!='arms'},indent=2))

if __name__=='__main__':main()
