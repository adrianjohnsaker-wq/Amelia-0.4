"""Development pilot for INTRON-POP (not registered): dev seeds 213099901 ... ; results are for design only."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import pop_world as P
from concurrent.futures import ProcessPoolExecutor
n = int(sys.argv[1]); seeds = range(213099901, 213099901 + n)
with ProcessPoolExecutor(4) as ex: rows = list(ex.map(P.run_seed, seeds, chunksize=1))
json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pilot_results.json'), 'w'))
import statistics as st
print('n', n)
for k in P.SHARES:
    r = [x['shares'][str(k)]['240'] for x in rows]
    nf_s = 9 * k; nf_a = 36 - nf_s
    print('silent founders %2d/36: living %.1f | silent lineages %.1f (%.2f per silent founder) | active lineages %.1f (%.2f per active founder) | births %.1f | meltdowns %.1f | failed prophecy %.1f' % (
        nf_s, st.mean(x['living'] for x in r), st.mean(x['silent_lineage'] for x in r), st.mean(x['silent_lineage'] for x in r) / nf_s if nf_s else float('nan'),
        st.mean(x['active_lineage'] for x in r), st.mean(x['active_lineage'] for x in r) / nf_a if nf_a else float('nan'), st.mean(x['births'] for x in r), st.mean(x['meltdowns'] for x in r), st.mean(x['failed_prophecy'] for x in r)))
