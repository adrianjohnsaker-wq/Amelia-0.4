"""Capture one current, unlabelled Orcasound Lab window; preserve its provenance."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

ROOT = 'https://s3-us-west-2.amazonaws.com/audio-orcasound-net/rpi_orcasound_lab/'
OUT = Path('live_source')
OUT.mkdir(exist_ok=True)


def read(url):
    if urlparse(url).hostname != 's3-us-west-2.amazonaws.com':
        raise ValueError('unexpected segment host')
    with urlopen(Request(url, headers={'User-Agent': 'Amelia04-acoustic-study/1.0'}), timeout=30) as response:
        return response.read()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


folder = read(ROOT+'latest.txt').decode().strip()
if not folder.isdigit(): raise ValueError('unexpected current session folder')
base = ROOT+'hls/'+folder+'/'
playlist = read(base+'live.m3u8').decode()
(OUT/'live.m3u8').write_text(playlist)
entries, stamp, duration = [], None, None
for line in playlist.splitlines():
    if line.startswith('#EXT-X-PROGRAM-DATE-TIME:'):
        stamp = line.split(':', 1)[1]
    elif line.startswith('#EXTINF:'):
        duration = float(line.split(':', 1)[1].split(',')[0])
    elif line and not line.startswith('#'):
        entries.append({'name':line.strip(), 'program_time':stamp, 'duration':duration})
        stamp, duration = None, None
if len(entries) < 8: raise ValueError('not enough completed live playlist segments')
selected = entries[-8:-1]  # seven completed segments, no signal-based selection
if any(x['program_time'] is None or x['duration'] is None for x in selected):
    raise ValueError('playlist lacks source time or duration')
if sum(x['duration'] for x in selected) < 60: raise ValueError('selected segments too short')
first = dt.datetime.fromisoformat(selected[0]['program_time'].replace('Z','+00:00'))
now = dt.datetime.now(dt.timezone.utc)
if abs((now-first).total_seconds()) > 600: raise ValueError('playlist is stale; cannot identify as current')
with (OUT/'combined.ts').open('wb') as f:
    for entry in selected:
        data = read(urljoin(base, entry['name']))
        entry['sha256'] = hashlib.sha256(data).hexdigest()
        entry['bytes'] = len(data)
        f.write(data)
subprocess.run(['ffmpeg','-y','-v','error','-i',str(OUT/'combined.ts'),'-ac','1',
                '-af','aresample=32000,atrim=end_sample=1920000','-c:a','flac',
                str(OUT/'orcasound_excerpt.flac')], check=True)
(OUT/'annotations.txt').write_text('')
manifest = {'provenance':'Current, unlabelled Orcasound Lab hydrophone stream; independently originating acoustic environment',
            'source_url':base+'live.m3u8','source_provider':'Orcasound / Orcasound Lab',
            'captured_utc':now.isoformat(),'first_segment_utc':first.isoformat(),
            'segments':selected,'excerpt_start_seconds':0,'excerpt_duration_seconds':60,
            'excerpt_sha256':sha(OUT/'orcasound_excerpt.flac'),
            'annotation_sha256':sha(OUT/'annotations.txt'),
            'caution':'No species or animal presence has been established. This is passive audio, not a dialogue.'}
(OUT/'SOURCE.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
print(json.dumps(manifest,indent=2,sort_keys=True))
