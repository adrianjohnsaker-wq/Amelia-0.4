"""Isolated live RAVE partner: one pulse in, one newly inferred sound out."""
import base64
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
import torch

torch.set_num_threads(1)
path=Path('/model/source.ts')
assert hashlib.sha256(path.read_bytes()).hexdigest()=='1710653e87e7ec8ca546a59139aa26b99a745ae3347abd4843bffee77dc50d70'
model=torch.jit.load(str(path),map_location='cpu').eval()
print(json.dumps({'ready':True,'source':'IIL Pond Brain marine-mammal RAVE','sha256':hashlib.sha256(path.read_bytes()).hexdigest()}),flush=True)
for line in sys.stdin:
    try:
        req=json.loads(line)
        x=np.frombuffer(base64.b64decode(req['audio_f32_b64']),dtype='<f4').copy()
        if len(x)!=49152:raise ValueError('expected exactly 49152 samples')
        torch.manual_seed(10000+int(req['step']))
        with torch.inference_mode():
            z=model.encode(torch.tensor(x).reshape(1,1,-1))
            y=model.decode(z).reshape(-1).detach().cpu().numpy().astype('<f4')
        if len(y)!=len(x) or not np.isfinite(y).all():raise ValueError('invalid source output')
        response={'step':req['step'],'samples':len(y),
                  'input_sha256':hashlib.sha256(x.tobytes()).hexdigest(),
                  'output_sha256':hashlib.sha256(y.tobytes()).hexdigest(),
                  'output_rms':float(np.sqrt(np.mean(y.astype(np.float64)**2))),
                  'audio_f32_b64':base64.b64encode(y.tobytes()).decode()}
    except Exception as e:
        response={'error':type(e).__name__+': '+str(e)}
    print(json.dumps(response,separators=(',',':')),flush=True)
