"""Non-secret, bounded source and renderer availability check."""
import datetime
import json
import os
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request

OUT = Path(os.environ.get('OUT','preflight_output'))
OUT.mkdir(parents=True, exist_ok=True)
record = {'started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(), 'checks':{}}


def request(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method='POST' if data else 'GET')
    try:
        with urllib.request.urlopen(req, timeout=30) as f:
            return f.status, f.read(2_000_000)
    except urllib.error.HTTPError as e:
        return e.code, b''
    except Exception as e:
        return None, type(e).__name__.encode()


key = os.environ.get('ANTHROPIC_API_KEY','').strip()
if key:
    status, body = request('https://api.anthropic.com/v1/models?limit=20', headers={'x-api-key':key,'anthropic-version':'2023-06-01'})
    info = {'key_present':True, 'http_status':status}
    if status == 200:
        info['model_ids'] = [x.get('id') for x in json.loads(body).get('data',[]) if x.get('id')]
else:
    info = {'key_present':False, 'http_status':None}
record['checks']['anthropic_relay'] = info

for i, fen in enumerate(['rnbqkbnr/pppppppp/8/8/4P3/8/PPPP1PPP/RNBQKBNR b KQkq - 0 1',
                         'rnbqkbnr/pppppppp/8/8/3P4/8/PPP1PPPP/RNBQKBNR b KQkq - 0 1']):
    payload = json.dumps({'fen':fen,'depth':8,'maxThinkingTime':50,'taskId':'amelia04-preflight-'+str(i)}).encode()
    status, body = request('https://chess-api.com/v1',data=payload,headers={'Content-Type':'application/json'})
    entry = {'http_status':status, 'fen':fen}
    if status == 200:
        try: entry['body'] = json.loads(body)
        except Exception: entry['body_parse_error'] = True
    elif status is None: entry['transport_error'] = body.decode()
    record['checks']['stockfish_'+str(i)] = entry

model = 'HuggingFaceTB/SmolLM2-360M-Instruct'
status, body = request('https://huggingface.co/api/models/'+model)
entry = {'model':model,'http_status':status}
if status == 200:
    obj = json.loads(body)
    entry.update({'revision':obj.get('sha'),'model_id':obj.get('id'),'private':obj.get('private'),'pipeline_tag':obj.get('pipeline_tag')})
record['checks']['independent_model'] = entry
(OUT/'PREFLIGHT.json').write_text(json.dumps(record,indent=2,sort_keys=True)+'\n')
print(json.dumps(record,indent=2,sort_keys=True))
