"""Exploratory train-on-first, evaluate-on-second acoustic-name decoding."""
import argparse
import json
from pathlib import Path
import numpy as np
import acoustic_bridge
import subdecadence


def load(path):return [json.loads(x) for x in Path(path).read_text().splitlines()]


def main():
    p=argparse.ArgumentParser();p.add_argument('--train',required=True);p.add_argument('--test',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    tr,te=load(a.train),load(a.test)
    X=np.array([r['feature']['normalised'] for r in tr]);Y=np.array([r['feature']['normalised'] for r in te]);mean=X.mean(axis=0)
    name=lambda rows:np.array([str(r['reading']['terminal_mesh']) for r in rows])
    hashed=lambda rows:np.array([str(subdecadence.deal({'values':r['feature']['normalised'],'state':'fixed'})['terminal_mesh']) for r in rows])
    labels,testlabels=name(tr),name(te)
    def prediction(trainlabels,test):
        groups={v:X[trainlabels==v].mean(axis=0) for v in set(trainlabels)}
        return np.array([groups.get(v,mean) for v in test])
    def measure(pred):return np.abs(pred-Y).mean(axis=0)
    actual=measure(prediction(labels,testlabels));base=measure(np.tile(mean,(len(Y),1)))
    h=measure(prediction(hashed(tr),hashed(te)))
    rng=np.random.default_rng(20261201)
    random_loss=[float(measure(prediction(labels[rng.permutation(len(labels))],testlabels)).mean()) for _ in range(999)]
    circular=[float(measure(prediction(np.roll(labels,i),testlabels)).mean()) for i in range(1,len(labels))]
    obs=float(actual.mean())
    result={'train_frames':len(tr),'test_frames':len(te),'training_source_seconds':'200–320',
            'test_source_seconds':'320–440','features':list(acoustic_bridge.FEATURE_NAMES),
            'structured_name_mean_absolute_error_by_feature':actual.tolist(),
            'constant_mean_absolute_error_by_feature':base.tolist(),
            'fixed_state_hash_mean_absolute_error_by_feature':h.tolist(),
            'structured_mean_absolute_error':obs,'constant_mean_absolute_error':float(base.mean()),
            'fixed_state_hash_mean_absolute_error':float(h.mean()),
            'unseen_test_names':sum(x not in set(labels) for x in testlabels),
            'training_name_permutation_mean_error':float(np.mean(random_loss)),
            'training_name_permutation_p_lower':(1+sum(v<=obs for v in random_loss))/1000,
            'training_name_circular_shift_mean_error':float(np.mean(circular)),
            'training_name_circular_shift_p_lower':(1+sum(v<=obs for v in circular))/(1+len(circular)),
            'qualification':'Post-hoc exploratory analysis of adjacent segments from one recording. Tests information retained by the designed encoding, not biological meaning, an independent replication, or a codebook ingression.'}
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__':main()
