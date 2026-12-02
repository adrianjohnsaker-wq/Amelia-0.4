"""Segmented exact replay of the DRIFT-1A-C1 live record.

Run from the root of an amelia-1.0 checkout; this file lives outside it and
imports only the genesis-frozen drift1a_c1 code found there. Nothing here
writes to the record.

  plan     open the record with the frozen Engine (genesis seal, frozen-file
           digests, chunk chain, tick and round order), then split the chunks
           into contiguous shards balanced by tick count.
  segment  replay each chunk of one shard from the previous chunk's committed
           arm states (fresh genesis graphs for chunk 0), requiring every tick
           record and the chunk's final states to match exactly.
  combine  require the shards to cover every planned chunk once, with every
           chunk passing, against the same chunk digests and head.

Each live run invocation also resumed from the last chunk's committed states,
so starting a segment there mirrors how the record was produced. A segment
first requires restore(snapshot) to reproduce the snapshot exactly; with that,
all segments matching implies the single replay from genesis matches.
"""
import argparse
import gzip
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from drift1a_c1.common import sha  # noqa: E402
from drift1a_c1.engine import Engine, NAMES, EpisodicSubstrate  # noqa: E402
from drift1a_c1.beacon import LiveBeacon, Sealer  # noqa: E402

SCHEMA = 'C1-segmented-replay-1'


def chunk_paths(root):
    return sorted((Path(root) / 'record/chunks').glob('*.json.gz'))


def load(path):
    raw = path.read_bytes()
    return sha(raw), json.loads(gzip.decompress(raw))


def plan(args):
    # Engine.__init__ performs the full chain, order and genesis-seal checks.
    engine = Engine(args.root, LiveBeacon(), Sealer())
    chunks = []
    for p in chunk_paths(args.root):
        h, c = load(p)
        chunks.append(dict(index=len(chunks), name=p.name, sha256=h, start=c['start'], ticks=len(c['records'])))
    total = sum(c['ticks'] for c in chunks)
    if total != engine.tick or not chunks or chunks[-1]['sha256'] != engine.head:
        raise ValueError('plan disagrees with engine chain walk')
    n = max(1, min(args.shards, len(chunks)))
    shards, cur, acc = [], [], 0
    for c in chunks:
        cur.append(c['index']);acc += c['ticks']
        remaining = len(chunks) - c['index'] - 1
        if len(shards) < n - 1 and (acc >= total * (len(shards) + 1) / n or remaining == n - 1 - len(shards)):
            shards.append(cur);cur = []
    shards.append(cur)
    shards = [s for s in shards if s]
    out = dict(schema=SCHEMA, ticks=total, head=engine.head, chunk_count=len(chunks), chunks=chunks,
               shards=[dict(shard=i, first=s[0], last=s[-1]) for i, s in enumerate(shards)])
    Path(args.out).write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')
    print(json.dumps(dict(ticks=total, head=engine.head, chunks=len(chunks),
                          shards=[(s[0], s[-1]) for s in shards])))


class Replayer:
    """The frozen Engine.advance bound to explicit starting state; no I/O."""
    advance = Engine.advance

    def __init__(self, g, beacon, arms, tick):
        self.g, self.beacon, self.arms, self.tick = g, beacon, arms, tick


def segment(args):
    p = json.loads(Path(args.plan).read_text())
    shard = p['shards'][args.shard]
    paths = chunk_paths(args.root)
    g = json.loads((Path(args.root) / 'genesis.json').read_text())
    beacon = LiveBeacon()
    results = []
    for i in range(shard['first'], shard['last'] + 1):
        planned = p['chunks'][i]
        h, chunk = load(paths[i])
        r = dict(index=i, name=paths[i].name, start=chunk['start'], ticks=len(chunk['records']), sha256=h)
        try:
            if paths[i].name != planned['name'] or h != planned['sha256'] or chunk['start'] != planned['start']:
                raise ValueError('chunk differs from plan')
            if i == 0:
                arms = {a: EpisodicSubstrate(g['graphs'][a]) for a in NAMES}
            else:
                ph, prev = load(paths[i - 1])
                if ph != p['chunks'][i - 1]['sha256'] or chunk['previous'] != ph:
                    raise ValueError('previous chunk differs from plan or chain')
                arms = {a: EpisodicSubstrate.restore(prev['states'][a]) for a in NAMES}
                if {a: s.snapshot() for a, s in arms.items()} != prev['states']:
                    raise ValueError('restore does not reproduce the committed states')
            engine = Replayer(g, beacon, arms, chunk['start'])
            for rec in chunk['records']:
                if engine.advance(rec['beacon'], rec['received_at']) != rec:
                    raise ValueError('replay mismatch at tick ' + str(rec['tick']))
            if {a: s.snapshot() for a, s in arms.items()} != chunk['states']:
                raise ValueError('checkpoint mismatch')
            r['status'] = 'PASS'
        except Exception as exc:
            r.update(status='FAIL', error=f'{type(exc).__name__}: {exc}')
        results.append(r)
        print(json.dumps(r), flush=True)
    out = dict(schema=SCHEMA, shard=args.shard, head=p['head'], chunks=results)
    Path(args.out).write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')
    if any(r['status'] != 'PASS' for r in results):
        sys.exit(1)


def combine(args):
    p = json.loads(Path(args.plan).read_text())
    seen = {}
    for f in args.results:
        x = json.loads(Path(f).read_text())
        if x['head'] != p['head']:
            raise SystemExit(f'{f}: head differs from plan')
        for r in x['chunks']:
            if r['index'] in seen:
                raise SystemExit(f'chunk {r["index"]} reported twice')
            seen[r['index']] = r
    missing = [c['index'] for c in p['chunks'] if c['index'] not in seen]
    wrong = [i for i, r in seen.items() if i >= p['chunk_count'] or r['sha256'] != p['chunks'][i]['sha256']]
    failed = [r for r in seen.values() if r['status'] != 'PASS']
    ticks = sum(r['ticks'] for r in seen.values() if r['status'] == 'PASS')
    exact = not missing and not wrong and not failed and ticks == p['ticks']
    out = dict(ticks=ticks, planned_ticks=p['ticks'], head=p['head'], chunks=len(seen),
               planned_chunks=p['chunk_count'], shards=len(args.results), missing=missing,
               digest_mismatch=wrong, failed=failed, exact_replay=exact)
    print(json.dumps(out, indent=2, sort_keys=True))
    if not exact:
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest='action', required=True)
    a = sub.add_parser('plan');a.add_argument('--root', default='drift1a_c1/recorded_live')
    a.add_argument('--shards', type=int, default=8);a.add_argument('--out', required=True)
    a = sub.add_parser('segment');a.add_argument('--root', default='drift1a_c1/recorded_live')
    a.add_argument('--plan', required=True);a.add_argument('--shard', type=int, required=True)
    a.add_argument('--out', required=True)
    a = sub.add_parser('combine');a.add_argument('--plan', required=True)
    a.add_argument('results', nargs='+')
    args = ap.parse_args()
    dict(plan=plan, segment=segment, combine=combine)[args.action](args)


if __name__ == '__main__':
    main()
