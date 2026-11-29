"""Real two-way audio loop with a pretrained, separately running RAVE source.

Control branches use recorded live inputs as yokes; the model is a built audio
transform, not a wild animal or an independently verified mind.
"""
import base64
import hashlib
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from scipy.signal import resample_poly
from scipy.io import wavfile

from acoustic_bridge import extract_frames
from reader import Reader
from forecast import Forecast

FS=48000
FRAME=49152
TICK=2048
DELAY_TICKS=1000
DELAY=DELAY_TICKS*TICK
N=24
HERE=Path(__file__).resolve().parent
OUT=Path(os.environ.get('AMELIA_ACTIVE_OUT','/out/active'))
OUT.mkdir(parents=True,exist_ok=True)


class Partner:
    def __init__(self):
        self.p=subprocess.Popen([sys.executable,'-u',str(HERE/'rave_worker.py')],
                                stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
        first=self.p.stdout.readline()
        data=json.loads(first)
        if not data.get('ready'):raise ValueError('source did not start')
        self.identity=data
    def query(self,x,i):
        arr=np.asarray(x,dtype='<f4')
        req={'step':i,'audio_f32_b64':base64.b64encode(arr.tobytes()).decode()}
        self.p.stdin.write(json.dumps(req,separators=(',',':'))+'\n');self.p.stdin.flush()
        line=self.p.stdout.readline()
        if not line:raise ValueError('source process stopped')
        ans=json.loads(line)
        if 'error' in ans:raise ValueError(ans['error'])
        out=np.frombuffer(base64.b64decode(ans.pop('audio_f32_b64')),dtype='<f4').copy()
        if hashlib.sha256(out.tobytes()).hexdigest()!=ans['output_sha256']:raise ValueError('response hash mismatch')
        return out,ans
    def close(self):
        self.p.stdin.close();self.p.wait(timeout=30)


def pulse(reader):
    end=reader.process.current_zone
    start=reader.transitions[-1]['from_zone'] if reader.transitions else end
    t=np.arange(FRAME,dtype=np.float64)/FS
    duration=FRAME/FS
    f0=450+180*start;f1=450+180*end
    phase=2*np.pi*(f0*t+(f1-f0)*t*t/(2*duration))
    y=np.sin(phase)*np.hanning(FRAME)
    y=y/max(float(np.sqrt(np.mean(y*y))),1e-12)*.07
    return y.astype('<f4'), {'from_zone':start,'to_zone':end,'start_hz':f0,'end_hz':f1,'rms':.07}


def features(response,history):
    # Model operates at 48kHz in 1.024s blocks. The first 1s is used for the
    # same acoustic features as the recorded-source study.
    x=resample_poly(response.astype(np.float64),2,3)[:32000]
    if len(x)!=32000 or np.sqrt(np.mean(x*x))<1e-12:raise ValueError('silent source frame')
    history.append(x)
    return extract_frames(np.concatenate(history[-10:]),min_frames=1)[-1]


def path_metric(events):
    steps=[s for e in events for s in e['steps']]
    pull=sum((s['from_zone'],s['to_zone']) in ((2,7),(3,6)) for s in steps)
    return {'events':len(events),'process_steps':len(steps),
            'target_crossings':pull,'target_crossing_share':pull/len(steps) if steps else 0,
            'mean_response_rms':float(np.mean([e['source']['output_rms'] for e in events])) if events else 0,
            'nonzero_output_fraction':sum(e['source']['output_rms']>1e-12 for e in events)/len(events) if events else 0,
            'release_steps':sum(s['experimental_release'] for s in steps),
            'destinations_in_warp':sum(e['to_zone'] in (3,6) for e in events)}


def output_record(arm, index, cue, response, source, data, input_desc):
    clean=[]
    for x in data['steps']:
        clean.append({'from_zone':x['from_zone'],'to_zone':x['to_zone'],'gate':x['gate'],
                      'experimental_release':x['experimental_release']})
    return {'arm':arm,'index':index,'input':{k:v for k,v in input_desc.items() if k!='audio'},'source':source,
            'source_features':cue,'terminal_entity':data['reading']['terminal_entity'],
            'terminal_score':data['reading']['terminal_score'],
            'from_zone':data['from_zone'],'to_zone':data['to_zone'],'steps':clean,
            'input_sha256':hashlib.sha256(input_desc['audio'].tobytes()).hexdigest(),
            'output_sha256':hashlib.sha256(response.tobytes()).hexdigest()}


def read_one(reader,response,i,history):
    f=features(response,history)
    out=reader.accept(f['normalised'],i,True)
    return f,out


def run_live():
    r=Reader();p=Partner();history=[];events=[];inputs=[];outputs=[];forecast=Forecast()
    try:
        with (OUT/'live.jsonl').open('w') as journal, (OUT/'forecasts_before_source.jsonl').open('w') as fj:
            for i in range(N):
                x,meta=pulse(r)
                prediction,design=forecast.predict(meta,r.snapshot())
                sealed={'index':i,'pulse_sha256':hashlib.sha256(x.tobytes()).hexdigest(),
                        'prediction':prediction,'trained_on_prior_responses':len(forecast.y)}
                fj.write(json.dumps(sealed,sort_keys=True)+'\n');fj.flush();os.fsync(fj.fileno())
                y,source=p.query(x,i)
                f,data=read_one(r,y,i,history)
                record=output_record('live',i,f,y,source,data,{**meta,'audio':x})
                record['forecast_before_source']=prediction
                forecast.update(design,f)
                journal.write(json.dumps(record,sort_keys=True)+'\n');journal.flush();os.fsync(journal.fileno())
                events.append(record);inputs.append(x);outputs.append(y)
    finally:p.close()
    np.savez_compressed(OUT/'live_audio.npz',inputs=np.stack(inputs),responses=np.stack(outputs))
    return np.stack(inputs),events


def run_yoked(arm, inputs):
    r=Reader();p=Partner();history=[];events=[];outputs=[]
    try:
        with (OUT/(arm+'.jsonl')).open('w') as journal:
            for i,x in enumerate(inputs):
                y,source=p.query(x,i)
                f,data=read_one(r,y,i,history)
                rec=output_record(arm,i,f,y,source,data,{'description':'yoked '+arm,'audio':x})
                journal.write(json.dumps(rec,sort_keys=True)+'\n');journal.flush();os.fsync(journal.fileno())
                events.append(rec);outputs.append(y)
    finally:p.close()
    np.savez_compressed(OUT/(arm+'_audio.npz'),inputs=inputs,responses=np.stack(outputs))
    return events


def run_mirror():
    r=Reader();history=[];events=[];signals=[]
    with (OUT/'mirror.jsonl').open('w') as journal:
        for i in range(N):
            x,meta=pulse(r)
            f,data=read_one(r,x,i,history)
            source={'output_rms':float(np.sqrt(np.mean(x.astype(np.float64)**2))),
                    'description':'same receiver\'s own prior outgoing pulse'}
            rec=output_record('mirror',i,f,x,source,data,{**meta,'audio':x})
            journal.write(json.dumps(rec,sort_keys=True)+'\n');journal.flush();os.fsync(journal.fileno())
            events.append(rec);signals.append(x)
    np.savez_compressed(OUT/'mirror_audio.npz',inputs=np.stack(signals))
    return events


def mirror_check(inputs):
    # Exact self-pulse vs phase-randomized sound with the same FFT magnitude.
    # This is a deliberately narrow echo-matcher instrument check, not the
    # full QUATERMASS semantic readout.
    rng=np.random.default_rng(17);pairs=[]
    for i,x in enumerate(inputs):
        spectrum=np.fft.rfft(x)
        ph=rng.uniform(-np.pi,np.pi,len(spectrum));ph[0]=0;ph[-1]=0
        noise=np.fft.irfft(spectrum*np.exp(1j*ph),n=len(x)).astype('<f4')
        slots=[x,noise];truth=[True,False]
        if rng.integers(2):slots.reverse();truth.reverse()
        scores=[float(np.dot(x.astype(np.float64),a.astype(np.float64)) /
                      max(np.linalg.norm(x.astype(np.float64))*np.linalg.norm(a.astype(np.float64)),1e-12)) for a in slots]
        chosen=int(np.argmax(scores))
        mismatch=float(np.max(np.abs(np.abs(np.fft.rfft(noise))-np.abs(spectrum)))/max(float(np.max(np.abs(spectrum))),1e-12))
        pairs.append({'index':i,'blind_scores':scores,'classified_us_slot':chosen,
                      'was_mirror':truth[chosen],'relative_magnitude_error':mismatch})
    return {'pairs':len(pairs),'correct':sum(x['was_mirror'] for x in pairs),'details':pairs,
            'scope':'Exact digitally generated self-pulse vs phase-randomized twin, judged by a new waveform comparator; this is not the full QUATERMASS semantic Z test.'}


def main():
    inputs,live=run_live()
    fullwave=inputs.reshape(-1)
    delayed=np.pad(fullwave,(DELAY,0))
    delayed=np.pad(delayed,(0,(-len(delayed))%FRAME)).reshape(-1,FRAME).astype('<f4')
    perm=np.random.default_rng(997).permutation(N)
    shuffled=inputs[perm]
    zero=np.zeros_like(inputs)
    de=run_yoked('delayed',delayed)
    sh=run_yoked('shuffled',shuffled)
    un=run_yoked('uncued',zero)
    mi=run_mirror()
    first=math.ceil(DELAY/FRAME)
    compare={'live':path_metric(live),'delayed_aligned':path_metric(de[first:first+N]),
             'shuffled':path_metric(sh),'uncued':path_metric(un),'mirror':path_metric(mi)}
    livepull=compare['live']['target_crossing_share']; liverate=compare['live']['nonzero_output_fraction']
    strict=all(livepull>compare[k]['target_crossing_share'] and liverate>compare[k]['nonzero_output_fraction'] for k in ('delayed_aligned','shuffled','uncued'))
    forecasts=[]
    for item in live:
        pred=item['forecast_before_source']
        if pred['full_hz'] is not None:
            actual=item['source_features']['centroid_hz']
            forecasts.append({'index':item['index'],'actual_hz':actual,
                              'full_error_hz':abs(pred['full_hz']-actual),
                              'matched_history_error_hz':abs(pred['base_hz']-actual),
                              'previous_error_hz':abs(pred['previous_hz']-actual)})
    fore={'n':len(forecasts),'target':'next source response spectral centroid in Hz',
          'full_mean_absolute_error_hz':float(np.mean([x['full_error_hz'] for x in forecasts])) if forecasts else None,
          'matched_history_mean_absolute_error_hz':float(np.mean([x['matched_history_error_hz'] for x in forecasts])) if forecasts else None,
          'previous_value_mean_absolute_error_hz':float(np.mean([x['previous_error_hz'] for x in forecasts])) if forecasts else None,
          'evaluation':'One sequential session; forecasts recorded before each source call, first four responses used for warm-up; no significance claim.',
          'events':forecasts}
    result={'source':'Intelligent Instruments Lab RAVE marine-mammal timbre model, separate process; built surrogate',
            'source_model_sha256':'1710653e87e7ec8ca546a59139aa26b99a745ae3347abd4843bffee77dc50d70',
            'live_exchanges':N,'tick_samples':TICK,'sample_rate':FS,'delay_ticks':DELAY_TICKS,
            'delay_seconds':DELAY/FS,'delay_exact_sample_yoke':bool(np.array_equal(delayed.reshape(-1)[DELAY:DELAY+len(fullwave)],fullwave)),
            'global_shuffled_yoke_equal':bool(np.array_equal(np.sort(shuffled.reshape(-1)),np.sort(fullwave))),
            'delay_alignment':'Evaluation starts at the first complete 1.024 s frame after the 42.667 s delay; this is not sample-aligned with live response frames.',
            'delayed_initial_silence_seconds':DELAY/FS,'shuffled_order':perm.tolist(),
            'comparisons':compare,'user_strict_contingency_rule_met_in_this_single_run':strict,
            'forecast':fore,
            'interpretation':'Fresh audio was generated in response to Amelia-selected audio. Nonzero output is a numerical proxy, not a vocalization detector; one built audio-transform run cannot establish C, a mind, or an ingression.',
            'mirror_echo_check':mirror_check(inputs),
            'formal_code':'unassigned; full Z/N/U/P/G and replicated outcomes not established'}
    (OUT/'RESULTS.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    # Small WAV excerpts allow the actual source interaction to be heard.
    wavfile.write(OUT/'first_amelia_pulse.wav',FS,inputs[0])
    liveaudio=np.load(OUT/'live_audio.npz')
    wavfile.write(OUT/'first_source_response.wav',FS,liveaudio['responses'][0])
    print(json.dumps({k:v for k,v in result.items() if k!='mirror_echo_check'},indent=2,sort_keys=True),flush=True)


if __name__=='__main__':main()
