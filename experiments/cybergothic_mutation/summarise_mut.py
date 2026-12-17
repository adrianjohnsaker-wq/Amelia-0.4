import json, lzma, sys, statistics as st
rows = json.loads(lzma.decompress(open(sys.argv[1], 'rb').read()))
def nu(rs, num='persisting', den='births_window'):
    sv = [r for r in rs if r['survived']]
    d = sum(r[den] for r in sv)
    return sum(r[num] for r in sv) / d if d else float('nan')
for arm in sorted({r['arm'] for r in rows}):
    print('==', arm, ' cell: survived/n | nu per birth | alive | melt share | genome mutations per world')
    Ss = sorted({r['S'] for r in rows}); Ms = sorted({r['M'] for r in rows})
    print('S\\M ' + ''.join(f'{M:>34}' for M in Ms))
    for S in Ss:
        cells = []
        for M in Ms:
            rs = [r for r in rows if r['arm'] == arm and r['S'] == S and r['M'] == M]
            sv = sum(r['survived'] for r in rs); dd = sum(r['deaths'] for r in rs)
            cells.append(f"{sv:>2}/{len(rs)} {nu(rs):5.3f} {st.mean(r['alive'] for r in rs):5.0f} {sum(r['melt'] for r in rs)/max(dd,1):4.2f} {st.mean(r['genome_mut'] for r in rs):6.0f}")
        print(f'{S:<4}' + ''.join(f'{c:>34}' for c in cells))
