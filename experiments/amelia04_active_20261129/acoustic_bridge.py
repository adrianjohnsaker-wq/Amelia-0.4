"""Five-syzygy acoustic bridge and canonical Subdecadence scoring.

The zone correspondence is an explicitly chosen encoding; it is not a
translation of whale calls. Quantization is lossy: retain the feature vector.
"""
import hashlib
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from scipy import signal

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / 'pandemonium'),str(HERE.parent / 'amelia04_ingression_20261129')]
import pandemonium
from subdecadence import PYLONS, SUITS, RANKS

FS = 32000
PAIRS = ((0,9),(1,8),(2,7),(3,6),(4,5))
FEATURE_NAMES = ('snr','pitch','rhythm','spectral_flux','centroid')


def _clip(x): return float(np.clip(x,0,1))


def extract_frames(audio, fs=FS, min_frames=10):
    audio = np.asarray(audio,dtype=np.float64).reshape(-1)
    if fs != FS or len(audio)%fs or len(audio)<min_frames*fs: raise ValueError('expected complete 32kHz frames')
    blocks = audio.reshape(-1,fs)
    rms = np.sqrt(np.mean(blocks*blocks,axis=1))
    # Unlabelled 10th percentile of the recording is an ambient proxy, not
    # a calibrated physical noise measurement; record it with the features.
    floor = max(float(np.quantile(rms,.1)),1e-12)
    freq = np.fft.rfftfreq(fs,1/fs)
    hann = np.hanning(fs)
    prev_spec = None
    rows = []
    for i, block in enumerate(blocks):
        raw = np.abs(np.fft.rfft((block-block.mean())*hann))
        power = raw**2
        if not np.isfinite(power).all() or power.sum()<=0: raise ValueError('silent or invalid frame')
        spec = raw/max(float(np.sum(raw)),1e-12)
        snr = 20*math.log10(max(float(rms[i]),1e-12)/floor)
        # Autocorrelation with a restricted candidate range; when the peak is
        # weak it is explicitly marked unavailable rather than assumed tonal.
        x = block-block.mean()
        autoc = signal.fftconvolve(x,x[::-1],mode='full')[fs-1:]
        lo, hi = 4, 161  # 200 Hz to 8 kHz at 32 kHz
        peaks,_ = signal.find_peaks(autoc[lo:hi])
        if len(peaks):
            lag = int(peaks[np.argmax(autoc[lo:hi][peaks])]+lo)
            confidence = max(0.0,min(1.0,float(autoc[lag]/max(autoc[0],1e-12))))
            pitch = fs/lag if confidence >= .25 else None
        else: pitch, confidence = None,0.0
        # 20ms amplitude envelopes, dominant modulation from 1 to 20 Hz.
        env = np.sqrt(np.mean(block.reshape(50,640)**2,axis=1))
        mod = np.abs(np.fft.rfft((env-env.mean())*np.hanning(len(env))))
        mf = np.fft.rfftfreq(len(env),.02)
        eligible = (mf>=1)&(mf<=20)
        rhythm = float(mf[eligible][np.argmax(mod[eligible])])
        mod_strength = float(np.max(mod[eligible])/max(np.sum(mod[eligible]),1e-12))
        flux = 0.0 if prev_spec is None else float(np.sum(np.maximum(spec-prev_spec,0)))
        prev_spec = spec
        centroid = float(np.sum(freq*power)/np.sum(power))
        values = [_clip(snr/30),
                  _clip(math.log(max(pitch,200)/200)/math.log(8000/200)) if pitch else .5,
                  _clip((rhythm-1)/19), _clip(flux/.5),
                  _clip(math.log(max(centroid,100)/100)/math.log(15900/100))]
        rows.append({'index':i,'rms':float(rms[i]),'ambient_rms_proxy':floor,'snr_db_proxy':snr,
                     'pitch_hz':pitch,'pitch_autocorrelation':confidence,
                     'modulation_hz':rhythm,'modulation_concentration':mod_strength,
                     'spectral_flux':flux,'centroid_hz':centroid,'normalised':values})
    return rows


def _card(suit, value):
    return {'card_id':suit+'-'+RANKS[value],'suit':suit,'rank':RANKS[value],'value':value}


def structured_deck(values, previous=None):
    v = np.asarray(values,dtype=float)
    if v.shape!=(5,) or not np.isfinite(v).all() or np.any(v<0) or np.any(v>1):
        raise ValueError('five finite normalized acoustic features required')
    old = np.asarray(previous,dtype=float) if previous is not None else v.copy()
    # Fixed pylon order receives dyads ranked by normalized contrast.
    order = sorted(range(5),key=lambda i:(-abs(float(v[i])-.5),i))
    hand, cross = [], []
    for i in order:
        low, high = PAIRS[i]
        selected = high if v[i]>=.5 else low
        hand.append(_card('clubs',selected))
        # Rising/unchanged features offer the opposite pole; falling features
        # offer their current pole. This avoids the constant-score degeneracy
        # of always providing all five exact complements.
        partner = 9-selected if v[i]>=old[i] else selected
        cross.append(_card('diamonds',partner))
    used = {c['card_id'] for c in hand+cross}
    rest = [_card(s,v) for s in SUITS for v in range(10) if _card(s,v)['card_id'] not in used]
    # The unaddressed 30 cards use a fixed, source-independent permutation;
    # leaving them grouped by suit would bias all subsequent hands.
    random.Random(20261129).shuffle(rest)
    deck = hand+cross+rest
    assert len(deck)==40 and len({c['card_id'] for c in deck})==40
    return deck, {'feature_order':[FEATURE_NAMES[i] for i in order],
                  'hand_values':[x['value'] for x in hand], 'cross_values':[x['value'] for x in cross],
                  'normalized_features':[float(x) for x in v],
                  'previous_features':[float(x) for x in old]}


def score_deck(deck):
    """Same pylon/pair/score rules as preserved Amelia Subdecadence."""
    remaining = list(deck)
    cumulative, aeons = 0, []
    while len(remaining)>=10:
        hand = [{**remaining.pop(0),'pylon':p} for p in PYLONS]
        cross = [remaining.pop(0) for _ in range(5)]
        available,pairs,unpaired = list(hand),[],[]
        for card in cross:
            index = next((i for i,a in enumerate(available) if a['value']+card['value']==9),None)
            if index is None: unpaired.append(card)
            else:
                left=available.pop(index)
                pairs.append({'set1_card_id':left['card_id'],'set2_card_id':card['card_id'],
                              'pylon':left['pylon'],'from_zone':left['value'],'to_zone':card['value'],
                              'score':abs(left['value']-card['value'])})
        pair_total=sum(x['score'] for x in pairs)
        penalty=sum(x['value'] for x in available)
        score=pair_total-penalty
        cumulative+=score
        aeons.append({'index':len(aeons)+1,'set1':hand,'set2':cross,'pairs':pairs,
                      'unmatched_set1':available,'unmatched_set2':unpaired,
                      'pair_total':pair_total,'unmatched_penalty':penalty,'score':score,'cumulative_score':cumulative})
        if cumulative<=0: break
    serial=abs(cumulative) if cumulative<=0 else None
    entry=pandemonium.data()['by_serial'][serial] if serial is not None and serial<=44 else None
    return {'aeons':aeons,'terminal_score':cumulative,'terminal_mesh':serial,
            'terminal_entity':entry,'result_state':'MESH_TERMINAL' if entry else 'DECK_EXHAUSTED_POSITIVE'}


def reading(values,previous=None):
    deck, mapping = structured_deck(values,previous)
    result = score_deck(deck)
    result['mapping']=mapping
    return result
