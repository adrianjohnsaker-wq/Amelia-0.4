"""Build the opaque cyclic source's conditional drive from real Jevon outputs.

The trained Jevon receives a fixed internally generated maze position and goal
for each phase/goal pair. Its top-ranked legal move is converted to 0..3 and
mixed into the opaque emission. Maze labels and directions are not delivered to
any experimental reader. The model and mapping are known to the ideal observer.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
PRIOR=REPO/'experiments/amelia_04_observable_probes_20261129'
sys.path.insert(0,str(PRIOR))
from exact_observer import JevonLikelihood,NAMES
from probe_design import observable_board

LAYOUT_SEED=980000000
DIRECTIONS=('north','east','south','west')
EXPECTED_WEIGHTS='42940a69544849f3e846f3e2119e3b01e769ba10ee1e21e68cd69203cfa4d64f'


def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)


def build():
    layout=observable_board(LAYOUT_SEED,12)
    if len(layout['probe_layout']['checkpoints'])<9:raise ValueError('backing source needs nine phase positions')
    runner=JevonLikelihood();runner.reset(layout)
    drives=np.zeros((8,9),dtype=np.int16)
    for phase,pos in enumerate(layout['probe_layout']['checkpoints'][:9]):
        ranked=runner.ranked(pos)
        for i,goal in enumerate(NAMES):drives[i,phase]=DIRECTIONS.index(ranked[goal][0])
    return {'layout_seed':LAYOUT_SEED,'source_model_sha256':EXPECTED_WEIGHTS,
            'direction_to_internal_drive':{k:i for i,k in enumerate(DIRECTIONS)},
            'drive_by_goal_and_phase':drives.tolist(),
            'scope':'Real Jevon top-choice table used internally; opaque readers see neither map nor directions.'}


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args()
    data=build();data['table_sha256']=hashlib.sha256(canonical(data['drive_by_goal_and_phase']).encode()).hexdigest()
    path=Path(a.out);path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():raise FileExistsError(path)
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'table_sha256':data['table_sha256'],'goals':len(data['drive_by_goal_and_phase']),
                      'phases':len(data['drive_by_goal_and_phase'][0]),'source_model_sha256':EXPECTED_WEIGHTS},indent=2))

if __name__=='__main__':main()
