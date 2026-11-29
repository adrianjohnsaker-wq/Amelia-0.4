#!/usr/bin/env bash
set -euo pipefail
out="$1"
mkdir -p "$out"
base='https://orcasound.net/data/product/biophony/SRKW/bouts/210825_1922-2007_OS_SRKW_L/210825_1922-2007_OS_SRKW_L'
curl -fLsS --retry 2 --max-time 240 "${base}.ogg" -o "$out/source.ogg"
curl -fLsS --retry 2 --max-time 60 "${base}.txt" -o "$out/annotations.txt"
ffprobe -v error -show_format -show_streams -of json "$out/source.ogg" > "$out/source_ffprobe.json"
ffmpeg -v error -y -ss 200 -i "$out/source.ogg" -t 120 -ac 1 -ar 32000 -c:a flac "$out/orcasound_excerpt.flac"
ffprobe -v error -show_format -show_streams -of json "$out/orcasound_excerpt.flac" > "$out/excerpt_ffprobe.json"
SOURCE_FOLDER="$out" python3 - <<'PY'
import datetime, hashlib, json, os
from pathlib import Path
p=Path(os.environ['SOURCE_FOLDER'])
def sha(name):
 h=hashlib.sha256()
 with (p/name).open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest()
original=json.loads((p/'source_ffprobe.json').read_text())
clip=json.loads((p/'excerpt_ffprobe.json').read_text())
duration=float(clip['format']['duration'])
if abs(duration-120)>0.05: raise ValueError('excerpt duration differs from requested 120 seconds')
record={'source':'Orcasound, Scott Veirs; Southern Resident killer whale acoustic bout, 25 August 2021',
 'source_page':'https://www.orcasound.tech/blog/exciting-s10-l-pod-calls-as-the-sun-sets-over-orcasound-lab',
 'audio_url':'https://orcasound.net/data/product/biophony/SRKW/bouts/210825_1922-2007_OS_SRKW_L/210825_1922-2007_OS_SRKW_L.ogg',
 'annotation_url':'https://orcasound.net/data/product/biophony/SRKW/bouts/210825_1922-2007_OS_SRKW_L/210825_1922-2007_OS_SRKW_L.txt',
 'license':'CC BY-NC-SA 4.0', 'retrieved_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'source_sha256':sha('source.ogg'),'annotation_sha256':sha('annotations.txt'),
 'excerpt_sha256':sha('orcasound_excerpt.flac'),'source_duration_seconds':float(original['format']['duration']),
 'excerpt_start_seconds':200,'excerpt_duration_seconds':duration,'sample_rate_hz':32000,'channels':1,
 'provenance':'independent real biological/environmental recording, archived, one-way; annotations are not model input'}
(p/'SOURCE.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
print(json.dumps(record,indent=2))
PY
rm "$out/source.ogg"
