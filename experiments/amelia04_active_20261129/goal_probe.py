"""Exploratory blocked-release recovery on the already inspected later clip."""
import argparse
import copy
import json
from pathlib import Path
import numpy as np

from reader import Reader,field


class BlockedReader(Reader):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw)
        self.blocked_pair=None
        self.alternative=None
        self.blocks=0
    def accept(self,values,index,with_subdecadence=True):
        f=field(values)
        possible=[z for z in range(10) if z not in (3,6,self.blocked_pair[1])]
        self.alternative=max(possible,key=lambda z:(f[z],-z))
        return super().accept(values,index,with_subdecadence)
    def _one(self,zone,offer):
        original=self.last_nonwarp_target
        if self.enable_release and self.process.current_zone==3 and self.warp_run>=12 and original==self.blocked_pair[1]:
            self.last_nonwarp_target=self.alternative
            self.blocks+=1
        try: return super()._one(zone,offer)
        finally:self.last_nonwarp_target=original


def evaluate(state,sequence,goal,full=True):
    r=copy.deepcopy(state)
    r.process.current_zone=3  # explicit experimental displacement
    r.warp_run=12
    r.blocked_pair=(3,goal)
    count=0;first=None;first_event=None;trace=[]
    for i,v in enumerate(sequence):
        row=r.accept(v,10000+i,full)
        for step in row['steps']:
            count+=1
            trace.append({'from_zone':step['from_zone'],'to_zone':step['to_zone'],
                          'gate':step['gate'],'experimental_release':step['experimental_release']})
            if first is None and step['to_zone']==goal:
                first=count
                first_event=i+1
    return {'goal':goal,'first_passage_steps':first,'censored_at_steps':count if first is None else None,
            'first_passage_event':first_event,
            'blocked_primary_attempts':r.blocks,'trace':trace}


def main():
    p=argparse.ArgumentParser();p.add_argument('--journal',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    rows=[json.loads(l) for l in Path(a.journal).read_text().splitlines()]
    vectors=[x['feature']['normalised'] for x in rows]
    cases=[]
    # Previously inspected 320--440s excerpt: S19 overlaps at offsets 339 and 379.
    # These are exploratory interventions, not an unseen or independent replication.
    for start in (19,59):
        baseline=BlockedReader()
        # Before the intervention, process real preceding source responses.
        baseline.blocked_pair=(3,-1)
        for i,v in enumerate(vectors[:start]):baseline.accept(v,i,True)
        seq=vectors[start:start+24]
        f=field(seq[0]);valid=[z for z in range(10) if z not in (3,6)]
        goal=max(valid,key=lambda z:(f[z],-z))
        rng=np.random.default_rng(71000+start)
        # Keep the intervention frame fixed, shuffle the same remaining vectors.
        perm=[0]+(rng.permutation(len(seq)-1)+1).tolist()
        true=evaluate(baseline,seq,goal,True)
        scrambled=evaluate(baseline,[seq[j] for j in perm],goal,True)
        direct=evaluate(baseline,seq,goal,False)
        cases.append({'source_second':320+start,'goal_zone':goal,'blocked_edge':[3,goal],
                      'frame_permutation':perm,'full':true,'feature_order_scrambled':scrambled,'direct_source_only':direct})
    out={'qualification':'Exploratory matched-state displaced-zone probe on two already inspected windows of the same recording. Feature-vector order is shuffled; no acoustic-spectrum-matched, independently replicated G claim is possible.',
         'cases':cases}
    Path(a.out).parent.mkdir(parents=True,exist_ok=True)
    Path(a.out).write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print(json.dumps(out,indent=2,sort_keys=True))


if __name__=='__main__':main()
