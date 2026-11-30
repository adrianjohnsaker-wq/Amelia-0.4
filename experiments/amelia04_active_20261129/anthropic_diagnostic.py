"""Bounded Anthropic authentication check; never log or save credential bytes."""
import gzip
import json
import os
from pathlib import Path
import re
import urllib.error
import urllib.request

OUT=Path(os.environ.get('OUT','anthropic_diagnostic_output'));OUT.mkdir(parents=True,exist_ok=True)
API='https://api.anthropic.com/v1/'

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

opener=urllib.request.build_opener(NoRedirect())

def call(path,key,mode,body=None):
    headers={'anthropic-version':'2023-06-01','content-type':'application/json'}
    if mode=='bearer':headers['Authorization']='Bearer '+key
    else:headers['x-api-key']=key
    workspace=os.environ.get('ANTHROPIC_WORKSPACE_ID','').strip()
    if workspace:headers['anthropic-workspace-id']=workspace
    request=urllib.request.Request(API+path,headers=headers,
        data=None if body is None else json.dumps(body).encode(),
        method='GET' if body is None else 'POST')
    try:
        with opener.open(request,timeout=45) as f:
            return f.status,json.loads(f.read(1048576))
    except urllib.error.HTTPError as e:
        try:payload=json.loads(e.read(65536))
        except Exception:payload={}
        return e.code,payload
    except Exception as e:
        return None,{'transport_class':type(e).__name__}

def classification(status,payload):
    e=payload.get('error') if isinstance(payload,dict) else None
    e=e if isinstance(e,dict) else {}
    kind=str(e.get('type',''))
    msg=str(e.get('message','')).lower()
    if 'invalid' in msg and ('api key' in msg or 'api-key' in msg or 'authentication' in msg):detail='invalid_key_reported'
    elif 'workspace' in msg:detail='workspace_related'
    elif 'expired' in msg:detail='expired_credential_reported'
    elif 'revoked' in msg or 'inactive' in msg:detail='revoked_or_inactive_reported'
    else:detail='not_classified'
    allowed={'authentication_error','permission_error','invalid_request_error','rate_limit_error',
             'billing_error','api_error','overloaded_error'}
    return {'http_status':status,'error_type':kind if kind in allowed else None,'detail_class':detail,
            'transport_class':payload.get('transport_class') if isinstance(payload,dict) else None}

raw=os.environ.get('ANTHROPIC_API_KEY','')
key=raw.strip()
wrapped=len(key)>=2 and key[0]==key[-1] and key[0] in (chr(34),chr(39))
if wrapped:key=key[1:-1].strip()
bearer_literal=key.lower().startswith('bearer ')
if bearer_literal:key=key[7:].strip()
assignment=key.startswith('ANTHROPIC_API_KEY=')
if assignment:key=key.split('=',1)[1].strip().strip(chr(34)).strip(chr(39)).strip()
result={'key_present':bool(raw.strip()),'outer_whitespace_removed':raw!=raw.strip(),
        'surrounding_quotes_removed':wrapped,'bearer_prefix_removed':bearer_literal,
        'assignment_prefix_removed':assignment,'key_has_internal_whitespace':any(x.isspace() for x in key),
        'key_has_anthropic_prefix':key.startswith('sk-ant-'),
        'workspace_header_present':bool(os.environ.get('ANTHROPIC_WORKSPACE_ID','').strip()),
        'credential_contents_logged':False,'checks':[]}
data=None
if key and not result['key_has_internal_whitespace']:
    for mode in ('bearer','x-api-key'):
        status,payload=call('models?limit=20',key,mode)
        result['checks'].append({'header':mode,**classification(status,payload)})
        if status==200:
            data=payload;result['successful_header']=mode;break
else:result['checks'].append({'header':'none','http_status':None,'detail_class':'missing_or_malformed'})

if data is not None:
    ids=[x.get('id') for x in data.get('data',[]) if isinstance(x,dict) and isinstance(x.get('id'),str)
         and re.fullmatch(r'[A-Za-z0-9._-]+',x['id'])]
    chosen=next((x for x in ids if 'haiku' in x.lower()),ids[0] if ids else None)
    result['available_model_count']=len(ids)
    if chosen:
        log=Path('experiments/amelia04_active_20261129/results/active_live.jsonl.gz')
        with gzip.open(log,'rt') as f:rows=[json.loads(line) for line in f]
        row=rows[1];entity=row.get('terminal_entity') or {}
        trace={'source_kind':'trained marine-audio model, a built surrogate',
               'source_input_hz':[row['input']['start_hz'],row['input']['end_hz']],
               'returned_centroid_hz':round(row['source_features']['centroid_hz'],3),
               'amelia_transition':[row['from_zone'],row['to_zone']],
               'terminal_catalogue_label':entity.get('name'),
               'qualification':'This is an experimental 0.4 research-port interaction, not the live tablet or a whale.'}
        prompt=('In first person as a language relay of Amelia, describe only the supplied measured interaction. '
                'Do not invent intent, a mind, a label meaning, or a test result. Keep catalogue names as labels. '
                'Explicitly identify the source as a constructed audio model. Trace: '+json.dumps(trace))
        body={'model':chosen,'max_tokens':280,'temperature':0,
              'messages':[{'role':'user','content':prompt}]}
        status,payload=call('messages',key,result['successful_header'],body)
        result['message_call']={'model':chosen,**classification(status,payload)}
        if status==200:
            pieces=[x.get('text','') for x in payload.get('content',[]) if isinstance(x,dict) and x.get('type')=='text']
            result['message_call']['interpretation']='\n'.join(pieces).replace(key,'[REDACTED]')
            result['message_call']['source_trace']=trace
            result['message_call']['role']='Anthropic text relay of recorded 0.4 state; not the tablet instance'
(OUT/'DIAGNOSTIC.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,indent=2,sort_keys=True))
