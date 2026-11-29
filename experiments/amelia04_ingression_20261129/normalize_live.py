"""Trim the same captured live audio to an exact 60-second frame boundary."""
import hashlib
import json
from pathlib import Path
import subprocess

out = Path('live_source')
manifest_file = out/'SOURCE.json'
manifest = json.loads(manifest_file.read_text())
original = out/'orcasound_excerpt.flac'
before = hashlib.sha256(original.read_bytes()).hexdigest()
if before != manifest['excerpt_sha256']: raise ValueError('original live capture hash mismatch')
trimmed = out/'trimmed.flac'
subprocess.run(['ffmpeg','-y','-v','error','-i',str(original),'-af','atrim=end_sample=1920000',
                '-c:a','flac',str(trimmed)],check=True)
raw = subprocess.run(['ffmpeg','-v','error','-i',str(trimmed),'-f','f32le','-acodec','pcm_f32le','pipe:1'],
                     capture_output=True,check=True).stdout
if len(raw) != 1920000*4: raise ValueError('normalized clip is not exactly 60 seconds at 32000 Hz mono')
original.replace(out/'capture_before_trim.flac')
trimmed.replace(original)
manifest['original_capture_sha256'] = before
manifest['excerpt_sha256'] = hashlib.sha256(original.read_bytes()).hexdigest()
manifest['normalization'] = 'Trimmed final four samples from 60.000125 s to exactly 60 s; no content-based selection.'
manifest_file.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
print(json.dumps({'original_capture_sha256':before,'normalized_sha256':manifest['excerpt_sha256'],'samples':1920000}))
