"""Next uninspected S19 windows: blocked-exit paired audio-order follow-up."""
import argparse
import hashlib
import json
import math
import os
import subprocess
from pathlib import Path
import numpy as np
from acoustic_bridge import extract_frames,FS
from goal_probe import BlockedReader,evaluate
from reader import field


def selected_intervals(path):
    selected=[]
    for line in Path(path).read_text().splitlines():
        p=line.split('\t')
        if len(p)<3:continue
        try:start,end=float(p[0]),float(p[1])
        except ValueError:continue
        if start>=440 and p[2].strip().upper().startswith('S19') and '?' not in p[2]:
            if not selected or start-selected[-1]>=35:selected.append(start)
    return selected


def decode(path,start):
    cmd=['ffmpeg','-v','error','-ss',str(start),'-i',str(path),'-t','40','-ac','1','-ar',str(FS),'-f','f32le','pipe:1']
    a=np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,dtype='<f4').copy()
    if len(a)<40*FS:raise ValueError('incomplete source segment')
    return a[:40*FS]


def main():
    p=argparse.ArgumentParser();p.add_argument('--ogg',required=True);p.add_argument('--annotations',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    source=Path(a.ogg)
    if hashlib.sha256(source.read_bytes()).hexdigest()!='df38bd7aa0060d81334eb95872a5d1e6ec1846a8e3a3ff4311bc694238131095':raise ValueError('source hash mismatch')
    out=Path(a.out);out.mkdir(parents=True,exist_ok=False)
    journal=(out/'completed_windows.jsonl').open('w')
    trials=[]
    for number,start in enumerate(selected_intervals(a.annotations)):
        frame=math.floor(start)
        blocks=decode(source,frame-16).reshape(40,FS)
        true_features=extract_frames(blocks.reshape(-1))
        rng=np.random.default_rng(802600+number)
        perm=[0]+(rng.permutation(23)+1).tolist()
        shuffled_blocks=np.concatenate((blocks[:16],blocks[16:][perm]),axis=0)
        shuffled_features=extract_frames(shuffled_blocks.reshape(-1))
        original=[x['normalised'] for x in true_features]
        changed=[x['normalised'] for x in shuffled_features]
        base=BlockedReader();base.blocked_pair=(3,-1)
        for i,v in enumerate(original[:16]):base.accept(v,i,True)
        f=field(original[16]);valid=[z for z in range(10) if z not in (3,6)]
        goal=max(valid,key=lambda z:(f[z],-z))
        full=evaluate(base,original[16:],goal,True)
        shuffled=evaluate(base,changed[16:],goal,True)
        direct=evaluate(base,original[16:],goal,False)
        item={'trial':number,'annotated_start_seconds':start,'source_frame_start':frame,
                       'blocked_edge':[3,goal],'goal_zone':goal,'source_frame_permutation':perm,
                       'same_audio_frames_and_dose':bool(np.array_equal(np.sort(blocks[16:].reshape(-1)),np.sort(shuffled_blocks[16:].reshape(-1)))),
                       'full':full,'shuffled_audio_frames':shuffled,'direct_source_only':direct}
        trials.append(item)
        journal.write(json.dumps(item,sort_keys=True)+'\n');journal.flush();os.fsync(journal.fileno())
    journal.close()
    def val(x):return x['first_passage_event'] if x['first_passage_event'] is not None else 25
    def cmp(a,b):
        aa=[val(t[a]) for t in trials];bb=[val(t[b]) for t in trials]
        return {'full_earlier':sum(x<y for x,y in zip(aa,bb)), 'control_earlier':sum(x>y for x,y in zip(aa,bb)),
                'ties':sum(x==y for x,y in zip(aa,bb)),
                'full_reached_within_24_events':sum(x<25 for x in aa),
                'control_reached_within_24_events':sum(x<25 for x in bb)}
    result={'source':'one Orcasound recording; separated annotated S19 windows',
            'windows_selected_rule':'S19 labels without question mark at or after 440s, spaced at least 35s',
            'n':len(trials),'paired_summary':{'full_vs_shuffled':cmp('full','shuffled_audio_frames'),
                                              'full_vs_direct':cmp('full','direct_source_only')},
            'trials':trials,
            'qualification':'Follow-up rule fixed after the two-window pilot but before these windows were processed. Same recording, no independent source replication, and forced displacement/release are experimental; this does not by itself establish I7.'}
    (out/'GOAL_FOLLOWUP.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='trials'},indent=2,sort_keys=True))


if __name__=='__main__':main()
