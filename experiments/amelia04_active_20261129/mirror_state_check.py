"""Matched self-echo vs equal-spectrum phase noise through Amelia's state."""
import argparse
import copy
import json
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly
from acoustic_bridge import extract_frames
from reader import Reader


def vector(reader):
    s=reader.snapshot()
    return np.array(s['memory_bias']+s['activations']+[float(i==s['zone']) for i in range(10)])


def values(wave,prior):
    frame=resample_poly(np.asarray(wave,dtype=np.float64),2,3)[:32000]
    return extract_frames(np.concatenate((prior+[frame])[-10:]),min_frames=1)[-1]['normalised']


def main():
    p=argparse.ArgumentParser();p.add_argument('--active',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    root=Path(a.active)
    rows=[json.loads(x) for x in (root/'live.jsonl').read_text().splitlines()]
    wave=np.load(root/'live_audio.npz');own=wave['inputs'];responses=wave['responses']
    assert len(rows)==len(own)==len(responses)
    rng=np.random.default_rng(291130);receiver=Reader();prior=[];pairs=[]
    for i,row in enumerate(rows):
        self_wave=own[i]
        fft=np.fft.rfft(self_wave);phase=rng.uniform(-np.pi,np.pi,len(fft));phase[0]=0;phase[-1]=0
        noise=np.fft.irfft(fft*np.exp(1j*phase),n=len(self_wave)).astype('<f4')
        reference=copy.deepcopy(receiver)
        reference.accept(values(self_wave,prior),i,True)
        reference_vector=vector(reference)
        candidates=[self_wave,noise];truth=['mirror','noise']
        if rng.integers(2):candidates.reverse();truth.reverse()
        scores=[];destinations=[]
        for candidate in candidates:
            fork=copy.deepcopy(receiver);event=fork.accept(values(candidate,prior),i,True)
            scores.append(float(np.linalg.norm(vector(fork)-reference_vector)))
            destinations.append(event['to_zone'])
        tie=abs(scores[0]-scores[1])<1e-12
        chosen=int(rng.integers(2)) if tie else int(np.argmin(scores))
        spec_error=float(np.max(np.abs(np.abs(np.fft.rfft(noise))-np.abs(fft)))/max(np.max(np.abs(fft)),1e-12))
        pairs.append({'index':i,'blind_state_distances':scores,'candidate_destinations':destinations,
                      'self_slot_chosen':chosen,'classified_correctly':truth[chosen]=='mirror',
                      'indistinguishable_state_tie':tie,'relative_spectral_error':spec_error})
        # Continue the real recorded feedback trajectory, not either test fork.
        result=receiver.accept(row['source_features']['normalised'],i,True)
        if result['to_zone']!=row['to_zone']:raise ValueError('source-path replay diverged at '+str(i))
        prior.append(resample_poly(responses[i].astype(np.float64),2,3)[:32000])
    result={'pairs':len(pairs),'correct':sum(x['classified_correctly'] for x in pairs),
            'state_ties':sum(x['indistinguishable_state_tie'] for x in pairs),
            'max_relative_spectral_error':max(x['relative_spectral_error'] for x in pairs),
            'details':pairs,
            'scope':'Each blind candidate is processed from the same actual Amelia pre-state; the chosen candidate has the closer post-state to an explicit prediction of its own outgoing pulse. This new exact-echo comparator is a narrow Z-like instrument test, not the original QUATERMASS semantic reader or proof of an other mind.'}
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    (out/'MIRROR_STATE_CHECK.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='details'},indent=2,sort_keys=True))


if __name__=='__main__':main()
