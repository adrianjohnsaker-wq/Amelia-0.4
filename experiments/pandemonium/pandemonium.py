"""The 45 lemurs of the Pandemonium Matrix, one for each unordered pair of the ten zones.

Loader, lookups and a validator over pandemonium-45.json (schema PF1_PANDEMONIUM_45_V1), which is copied verbatim from the
Amelia---Orange repository (experiments/pf1/); see PROVENANCE.md. The table is the runtime subset the PF-1 scanner used: serial, primary name,
pitch and classification. Aliases, epithets, rites and the rest of the CCRU text are omitted on purpose (NAMING_CATALOGUE_SCOPE.md).

A lemur is a LABEL for a pair of zones. It is not evidence of an entity (the codebook says the same of every CCRU name).
"""
import json
import os
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, 'pandemonium-45.json')
ZONES = 10


def serial_of_pair(a, b):
    """The Mesh serial of the unordered pair {a, b}, a != b: C(hi, 2) + lo (0-1 is 0, 0-2 is 1, 1-2 is 2, 0-3 is 3, ..., 8-9 is 44)."""
    lo, hi = (a, b) if a < b else (b, a)
    if lo == hi or not (0 <= lo and hi < ZONES):
        raise ValueError('a lemur is a pair of two different zones in 0..9')
    return hi * (hi - 1) // 2 + lo


def load(path=PATH):
    with open(path, encoding='utf-8') as handle:
        table = json.load(handle)
    entries = table['entries']
    by_serial = {e['serial']: e for e in entries}
    by_pair = {tuple(e['zones']): e for e in entries}
    return {'table': table, 'entries': entries, 'by_serial': by_serial, 'by_pair': by_pair}


def validate(data=None):
    """Raise AssertionError unless the table is the complete Matrix: 45 distinct lemurs, one per unordered zone pair, serials 0 to 44 in the canonical order."""
    d = data or load()
    entries = d['entries']
    assert d['table']['schema'] == 'PF1_PANDEMONIUM_45_V1'
    assert len(entries) == 45
    assert sorted(e['serial'] for e in entries) == list(range(45))
    assert set(d['by_pair']) == set(combinations(range(ZONES), 2))
    names = set()
    for e in entries:
        lo, hi = e['zones']
        assert 0 <= lo < hi < ZONES
        assert e['serial'] == serial_of_pair(lo, hi), e
        assert e['key'] == '%d-%d' % (lo, hi), e
        assert e['netSpan'] == '%d::%d' % (hi, lo), e
        assert e['mesh'] == 'Mesh-%02d' % e['serial'], e
        assert e['name'] and e['name'] not in names, e
        assert e['pitch'] and e['classification'], e
        names.add(e['name'])
    return True


_DATA = None


def data():
    global _DATA
    if _DATA is None:
        _DATA = load()
    return _DATA


def lemur(a, b):
    """The lemur of the pair {a, b}; None when a == b (a recurrence names no lemur)."""
    if a == b:
        return None
    return data()['by_serial'][serial_of_pair(a, b)]


def lemurs_of_path(zones):
    """The lemur of each consecutive step of a zone path (None for a recurrence)."""
    return [lemur(zones[i], zones[i + 1]) for i in range(len(zones) - 1)]


def gate_relation(a, b, mask):
    """How the lemur's two zones are joined in a directed gate graph (mask[o][d] truthy = a gate o to d): 'both', 'a>b', 'b>a' or 'none'."""
    ab, ba = bool(mask[a][b]), bool(mask[b][a])
    return 'both' if ab and ba else ('a>b' if ab else ('b>a' if ba else 'none'))


if __name__ == '__main__':
    validate()
    print('Pandemonium table valid: 45 lemurs, one per unordered zone pair, serials 0 to 44 in canonical order')
