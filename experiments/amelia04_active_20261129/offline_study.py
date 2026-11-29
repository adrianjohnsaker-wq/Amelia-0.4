"""Read the preserved acoustic record through the five-syzygy 0.4 bridge."""
import argparse
import copy
import json
import math
import subprocess
from collections import Counter
from pathlib import Path
import numpy as np

from acoustic_bridge import FS, extract_frames, reading
from reader import Reader
import subdecadence


def audio(path):
    raw=subprocess.run(['ffmpeg','-v','error','-i',str(path),'-ac','1','-ar',str(FS),
                        '-f','f32le','pipe:1'],capture_output=True,check=True).stdout
    a=np.frombuffer(raw,dtype='<f4').astype(np.float64)
    if len(a)%FS: raise ValueError('incomplete frame')
    return a


def phase_randomize(a, seed=20261130):
    f=np.fft.rfft(a)
    phase=np.random.default_rng(seed).uniform(-np.pi,np.pi,len(f))
    phase[0]=0
    if len(a)%2==0:phase[-1]=0
    return np.fft.irfft(f*np.exp(1j*phase),n=len(a))


def info(a,b):
    n=len(a)
    joint=Counter(zip(a,b)); aa=Counter(a);bb=Counter(b)
    return sum(c/n*math.log2(c*n/(aa[x]*bb[y])) for (x,y),c in joint.items())


def shuffle_test(a,b,seed=20261130,n=999):
    rng=np.random.default_rng(seed)
    observed=info(a,b)
    samples=[info(a,list(np.asarray(b,dtype=object)[rng.permutation(len(b))])) for _ in range(n)]
    circular=[info(a,list(np.roll(np.asarray(b,dtype=object),k))) for k in range(1,len(b))]
    return {'observed_bits':observed,'permutation_mean_bits':float(np.mean(samples)),
            'permutation_p_upper':(1+sum(x>=observed for x in samples))/(n+1),
            'circular_shift_mean_bits':float(np.mean(circular)),
            'circular_shift_p_upper':(1+sum(x>=observed for x in circular))/(1+len(circular)),
            'permutations':n,'warning':'S19-marked versus not marked, not confirmed S19 versus confirmed absence; exploratory.'}


def s0(rows):
    x=np.array([r['normalised'] for r in rows]);rng=np.random.default_rng(20261130)
    metric=lambda y:float(np.mean(np.linalg.norm(np.diff(y,axis=0),axis=1)))
    obs=metric(x);null=[metric(x[rng.permutation(len(x))]) for _ in range(999)]
    return {'observed_adjacent_distance':obs,'shuffle_mean':float(np.mean(null)),
            'empirical_p_lower':(1+sum(v<=obs for v in null))/1000,'permutations':999}


def raw_band_s0(samples):
    blocks=np.asarray(samples).reshape(-1,FS)
    freq=np.fft.rfftfreq(FS,1/FS);edges=np.geomspace(100,15900,11);window=np.hanning(FS)
    rows=[]
    for block in blocks:
        power=np.abs(np.fft.rfft((block-block.mean())*window))**2
        bands=np.array([np.sqrt(power[(freq>=a)&(freq<b)].sum()) for a,b in zip(edges[:-1],edges[1:])])
        rows.append({'normalised':(bands/bands.sum()).tolist()})
    return s0(rows)


def annotations(path,offset,n):
    spans=[]
    for line in Path(path).read_text().splitlines():
        p=line.split('\t')
        if len(p)<3: continue
        try: a,b=float(p[0]),float(p[1])
        except ValueError:continue
        if p[2].strip().upper().startswith('S19') and '?' not in p[2]: spans.append((a,b))
    return [int(any(a<offset+i+1 and b>offset+i for a,b in spans)) for i in range(n)]


def run_arm(samples, mode, enable_release=True):
    features=extract_frames(samples);reader=Reader(enable_release=enable_release);events=[]
    for i,f in enumerate(features):
        before=reader.snapshot()
        direct=copy.deepcopy(reader)
        out=reader.accept(f['normalised'],i,True)
        counter=direct.accept(f['normalised'],i,False)
        events.append({'index':i,'feature':f,'before':before,'reading':out['reading'],
                       'source_field':out['source_field'],'attention':out['attention'],
                       'from_zone':out['from_zone'],'to_zone':out['to_zone'],
                       'release_used':out['release_used'],'steps':out['steps'],
                       'same_state_direct_to_zone':counter['to_zone'],
                       'same_state_route_changed':out['to_zone']!=counter['to_zone'],
                       'after':reader.snapshot()})
    return reader,events


def similarity_audit(rows):
    rng=np.random.default_rng(9988)
    ours_equal=hash_equal=eligible=0
    old=None
    for row in rows:
        v=np.array(row['normalised']);pert=np.clip(v+rng.normal(0,.001,5),0,1)
        a=reading(v,old)['terminal_mesh'];b=reading(pert,old)['terminal_mesh']
        h1=subdecadence.deal({'values':v.tolist(),'state':'fixed'})['terminal_mesh']
        h2=subdecadence.deal({'values':pert.tolist(),'state':'fixed'})['terminal_mesh']
        ours_equal+=int(a==b);hash_equal+=int(h1==h2);eligible+=1
        old=v.tolist()
    return {'frames':eligible,'structured_same_terminal_under_small_feature_perturbation':ours_equal,
            'hash_same_terminal_under_small_feature_perturbation':hash_equal,
            'sd_per_normalized_feature':.001,'qualification':'Stability of this encoding; not proof of intrinsic name semantics.'}


def summary(events):
    names=Counter((x['reading']['terminal_entity'] or {}).get('name','NO_TERMINAL') for x in events)
    regions=Counter('Warp' if x['to_zone'] in (3,6) else 'Plex' if x['to_zone'] in (0,9) else 'Time-Circuit' for x in events)
    return {'frames':len(events),'names':dict(names),'regions':dict(regions),
            'route_changes_against_same_state_direct':sum(x['same_state_route_changed'] for x in events),
            'forced_release_events':sum(x['release_used'] for x in events),
            'all_events_admitted':all(any(d['applied'] for s in x['steps'] for d in s['decisions']) for x in events)}


def main():
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--annotations',required=True)
    p.add_argument('--offset',type=int,required=True);p.add_argument('--out',required=True);a=p.parse_args()
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    raw=audio(a.source);n=len(raw)//FS
    rows=extract_frames(raw)
    order={'five_features':s0(rows),'ten_spectral_bands':raw_band_s0(raw)} # before any reader
    perm=np.random.default_rng(420).permutation(n)
    shuffled=raw.reshape(n,FS)[perm].reshape(-1)
    phase=phase_randomize(raw)
    # The phase control preserves the global Fourier magnitude, not each
    # one-second frame's energy. Frame shuffle preserves exact frame dose.
    spectral_error=float(np.max(np.abs(np.abs(np.fft.rfft(phase))-np.abs(np.fft.rfft(raw))))/np.max(np.abs(np.fft.rfft(raw))))
    full,ev=run_arm(raw,'full')
    no_release,er=run_arm(raw,'no_release',enable_release=False)
    scr,es=run_arm(shuffled,'shuffled')
    noi,en=run_arm(phase,'phase')
    # Labels are joined only after all three source arms are finished.
    labels=annotations(a.annotations,a.offset,n)
    names=[str(x['reading']['terminal_mesh']) for x in ev]
    name_test=shuffle_test(labels,names)
    # Input categories and next-step destinations in matched source order.
    source_tokens=[','.join('1' if v>=.5 else '0' for v in x['feature']['normalised']) for x in ev]
    shuffled_tokens=[','.join('1' if v>=.5 else '0' for v in x['feature']['normalised']) for x in es]
    used={'full_bits':info(source_tokens,[x['to_zone'] for x in ev]),
          'frame_scrambled_bits':info(shuffled_tokens,[x['to_zone'] for x in es]),
          'phase_scrambled_bits':info([','.join('1' if v>=.5 else '0' for v in x['feature']['normalised']) for x in en],
                                     [x['to_zone'] for x in en]),
          'qualification':'Raw plug-in mutual information; no finite-sample correction or inference is claimed.'}
    before_full=full.snapshot();before_scr=scr.snapshot()
    silent_full=full.silent(1440);silent_scr=scr.silent(1440)
    after_full=full.snapshot();after_scr=scr.snapshot()
    norm=lambda x,y:float(np.linalg.norm(np.array(x['memory_bias'])-np.array(y['memory_bias'])))
    start_delta=norm(before_full,before_scr);end_delta=norm(after_full,after_scr)
    persistence={'steps':1440,'kind':'simulated process steps, not 24 hours of elapsed wall time',
                 'memory_bias_separation_before':start_delta,'memory_bias_separation_after':end_delta,
                 'retained_ratio':end_delta/start_delta if start_delta>1e-12 else None,
                 'requested_hypothetical_1440_step_half_life_retention':.5,
                 'qualification':'Illustrative state separation, not a measured dose-decay model or completed Codebook P.'}
    result={'source_offset':a.offset,'frames':n,'s0':order,'annotated_s19_frames':sum(labels),
            'name_information':name_test,'name_stability':similarity_audit(rows),
            'phase_control_relative_spectral_magnitude_error':spectral_error,
            'arms':{'full':summary(ev),'without_release':summary(er),'frame_shuffled':summary(es),'phase_shuffled':summary(en)},
            'source_transition_information':used,'simulated_silence':persistence,
            'formal_code':'unassigned','reason':'Z, N, P and G are not established by this exploratory run.'}
    for name,data in [('SOURCE_ORDER.json',order),('RESULTS.json',result),
                      ('SILENCE.json',{'full':silent_full,'shuffled':silent_scr}),
                      ('ANNOTATIONS_AFTER.json',{'labels':labels})]:
        (out/name).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    for name,events in [('full',ev),('without_release',er),('frame_shuffled',es),('phase_shuffled',en)]:
        with (out/(name+'.jsonl')).open('w') as f:
            for item in events:f.write(json.dumps(item,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps(result,indent=2,sort_keys=True),flush=True)


if __name__=='__main__':main()
