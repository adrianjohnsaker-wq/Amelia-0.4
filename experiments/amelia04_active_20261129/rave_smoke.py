"""Verify the independently trained RAVE audio model on two fresh stimuli."""
import hashlib
import json
from pathlib import Path
import numpy as np
import torch
from scipy.io import wavfile

torch.set_num_threads(1)
torch.manual_seed(17)
source = Path('/model/source.ts')
actual_sha = hashlib.sha256(source.read_bytes()).hexdigest()
assert actual_sha == '1710653e87e7ec8ca546a59139aa26b99a745ae3347abd4843bffee77dc50d70'
model = torch.jit.load(str(source),map_location='cpu').eval()
fs, n = 48000, 49152
t = np.arange(n,dtype=np.float32)/fs
stimuli = [0.2*np.sin(2*np.pi*frequency*t)*np.hanning(n).astype(np.float32) for frequency in (500,1800)]
outputs = []
for i, x in enumerate(stimuli):
    torch.manual_seed(17)
    with torch.inference_mode():
        z = model.encode(torch.tensor(x).reshape(1,1,-1))
        y = model.decode(z).reshape(-1).detach().cpu().numpy()
    if not np.isfinite(y).all() or len(y)<100: raise ValueError('Invalid model output')
    outputs.append(y)
    wavfile.write('/out/stimulus_%d.wav'%i,fs,x)
    wavfile.write('/out/response_%d.wav'%i,fs,np.clip(y,-1,1).astype(np.float32))
m = min(map(len,outputs))
metric = float(np.sqrt(np.mean((outputs[0][:m]-outputs[1][:m])**2)))
result = {'model_sha256':actual_sha,'output_lengths':[len(x) for x in outputs],
          'response_rms':[float(np.sqrt(np.mean(x*x))) for x in outputs],
          'same_seed_output_difference_rms':metric,'model_input_sample_rate':fs,
          'interpretation':'Two newly synthesized test inputs were processed by the loaded RAVE model. This tests conditional transformation, not agency.'}
Path('/out/SMOKE.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
