"""Print the tables of PILOT_DISCLOSURE.md from the saved pilot results (no simulation)."""
import json, lzma, statistics as st
def load(f): return json.loads(lzma.decompress(open(f'pilot_results/{f}.json.xz', 'rb').read()))
def table(rows, arm, S, Ks):
    out = ['| K | survived | births per world | genome mutations | opcode-matrix rewrites | meltdowns | persisting per birth |', '|---|---|---|---|---|---|---|']
    for K in Ks:
        rs = [r for r in rows if r['arm'] == arm and r['S'] == S and r['M'] == K]
        sv = [r for r in rs if r['survived']]; d = sum(r['births_window'] for r in sv)
        nu = sum(r['persisting'] for r in sv) / d if d else float('nan')
        out.append(f"| {K:g} | {len(sv)}/{len(rs)} | {st.mean(r['births_total'] for r in rs):.0f} | {st.mean(r['genome_mut'] for r in rs):.0f} | "
                   f"{st.mean(r['op_mut'] for r in rs):.0f} | {st.mean(r['melt'] for r in rs):.0f} | {nu:.2f} |")
    return '\n'.join(out)
m1, m2, m3, m4 = load('pilot_mut1'), load('pilot_mut2'), load('pilot_mut3_endogenous'), load('pilot_mut4_lowK')
print('### Table M1. Surplus-driven mutation added to the native rate (canonical graph, S = 2.0, population cap 1,500; K = 0 pools both pilots, K = 1 to 30 from the first pilot (12 seeds), K = 100 to 1000 from the second (8 seeds))\n')
print(table(m1 + m2, 'canonical', 2.0, [0, 1, 3, 10, 30, 100, 300, 1000]))
print('\n### Table M2. All mutation surplus-driven, none native (canonical graph, S = 2.0; K = 0 means no mutation at all; 8 seeds per K, 16 where two pilots overlap)\n')
print(table(m4 + m3, 'canonical', 2.0, [0, 0.1, 0.3, 1, 3, 10, 30, 100]))
print('\n### Table M3. The same on the random graph with one Warp exit (S = 2.0)\n')
print(table(m4 + m3, 'open', 2.0, [0, 0.1, 0.3, 1, 3, 10, 30, 100]))
