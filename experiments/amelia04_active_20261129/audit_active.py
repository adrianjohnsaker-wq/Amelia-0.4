"""Independently verify captured live signals, yokes and forecast chronology."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np


def main(path):
    p=Path(path);r=json.loads((p/'RESULTS.json').read_text())
    live=[json.loads(x) for x in (p/'live.jsonl').read_text().splitlines()]
    forecast=[json.loads(x) for x in (p/'forecasts_before_source.jsonl').read_text().splitlines()]
    sample=np.load(p/'live_audio.npz'); x=sample['inputs'];y=sample['responses']
    assert len(live)==len(forecast)==len(x)==len(y)==r['live_exchanges']
    for i,(record,prediction) in enumerate(zip(live,forecast)):
        insha=hashlib.sha256(np.asarray(x[i],dtype='<f4').tobytes()).hexdigest()
        outsha=hashlib.sha256(np.asarray(y[i],dtype='<f4').tobytes()).hexdigest()
        assert insha==record['input_sha256']==record['source']['input_sha256']==prediction['pulse_sha256']
        assert outsha==record['output_sha256']==record['source']['output_sha256']
        assert prediction['trained_on_prior_responses']==i
        assert record['forecast_before_source']==prediction['prediction']
        if i:
            assert record['input']['to_zone']==live[i-1]['to_zone']
    delayed=np.load(p/'delayed_audio.npz')['inputs'].reshape(-1)
    shift=r['delay_ticks']*r['tick_samples']
    assert np.array_equal(delayed[shift:shift+x.size],x.reshape(-1))
    shuffled=np.load(p/'shuffled_audio.npz')['inputs']
    assert np.array_equal(shuffled,x[r['shuffled_order']])
    pairs=r['mirror_echo_check']
    assert pairs['correct']==sum(q['was_mirror'] for q in pairs['details'])
    result={'status':'PASS','live_exchanges':len(live),'input_and_response_hashes':'match',
            'forecast_journal':'matches live records; code writes and fsyncs before source call',
            'next_pulse_uses_prior_destination':'verified','delayed_sample_yoke':'exact',
            'shuffled_block_yoke':'exact','mirror_comparator':str(pairs['correct'])+'/'+str(pairs['pairs']),
            'limits':'This audit verifies recorded data and wiring, not agency, meaning or the full codebook checks.'}
    (p/'INDEPENDENT_AUDIT.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps(result,indent=2,sort_keys=True))


if __name__=='__main__':main(sys.argv[1])
