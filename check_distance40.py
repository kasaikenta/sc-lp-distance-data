"""Check Appendix D.2 records and the explicit X logical support of Result 2."""
from collections import Counter
import gzip
import hashlib
import json
import math
from pathlib import Path

from reproduce import rank

if not __debug__:
    raise RuntimeError('Enable Python assertions')

ROOT = Path(__file__).resolve().parent
E = ROOT / 'evidence'
P = 192000


def read(name):
    return json.loads((ROOT / name).read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def coverage():
    summary = read('evidence/result38.json')
    for name, h in summary['files'].items():
        assert digest((E / name).read_bytes()) == h, name
    assert (summary['weight'], summary['depth'], summary['mode'], summary['roots'],
            summary['units_per_sector'], summary['multiplier']) == (38, 7, 5, 10, P, 7919)
    assert math.gcd(7919, P) == 1
    frontier = [summary['boundary'][s][0] for s in 'XZ']
    assert frontier == [244722, 243708]
    batches = summary['batches']
    assert [(b['platform'], b['method'], b['completed']) for b in batches] == [
        ('TSUBAME', 0, 110085), ('local', 1, 9011),
        ('TSUBAME', 2, 256504), ('local', 2, 8400)]
    seen = bytearray(2 * P)
    paths = [0, 0]
    visits = 0
    with gzip.open(E / 'w38.jsonl.gz') as stream:
        for batch in batches:
            prev = -1
            counts = [0, 0]
            nodes = 0
            for _ in range(batch['completed']):
                i, n, k, f, roots, ms, support = json.loads(next(stream))
                assert all(type(v) is int for v in (i, n, k, f, roots, ms))
                assert prev < i < 2 * P and not seen[i]
                assert support == [] and ms >= 0 and roots == 10 and f == frontier[i % 2]
                assert n >= k == len(range(7919 * (i // 2) % P, f, P))
                prev = i
                seen[i] = 1
                counts[i % 2] += 1
                paths[i % 2] += k
                nodes += n
            assert counts == [batch['X'], batch['Z']] and nodes == batch['visits']
            assert digest(seen) == batch['bitmap_sha256']
            visits += nodes
        assert next(stream, None) is None
    assert paths == frontier and all(seen)
    assert summary['completed'] == sum(seen) == 384000 and summary['remaining'] == 0
    assert summary['hits'] == [] and visits == summary['nodes'] == 15119512210004
    controls = summary['replayed']
    assert len(controls) == len({r[0] for r in controls}) == 8
    for i, n, k, f, roots, ms, support in controls:
        assert 0 <= i < 2 * P and f == frontier[i % 2] and roots == 10
        assert support == [] and ms >= 0 and n >= k == len(range(7919 * (i // 2) % P, f, P))
    print('APM W=38: 384000 unique completed units, 192000 per sector, no hits.')
    return summary


def witness():
    hit = read('witness40.json')
    assert hit['index_origin'] == 0 and hit['order'] == 'q = 485c + z'
    assert hit['platform'] == 'TSUBAME' and hit['sector'] == 'X' and hit['weight'] == 40
    assert (hit['depth'], hit['mode'], hit['units_per_sector']) == (7, 5, P)
    assert hit['search_exhausted'] is False and hit['paired_Z'] == 'upper48.json'
    i, visits, owned, f, roots, ms, ordered = hit['record']
    assert i == hit['partition'] == 30756 and 7919 * (i // 2) % P == hit['residue'] == 50382
    assert (visits, owned, f, roots) == (7902036, 2, 242383, 5) and ms >= 0
    x = set(ordered)
    assert sorted(x) == hit['support'] and len(x) == len(ordered) == 40
    assert all(type(q) is int and 0 <= q < 3880 for q in x)
    H = {}
    for side in 'XZ':
        raw = (ROOT / f'code-H{side}.txt').read_bytes()
        assert digest(raw) == hit['hashes'][f'H{side}.txt']
        rows = [set(map(int, line.split())) for line in raw.splitlines()]
        assert len(rows) == 1455 and rank(rows) == 1453 and all(len(r) == 8 for r in rows)
        # Summing zero syndrome entries gives the weight modulo two.
        assert Counter(q for row in rows for q in row) == {q: 3 for q in range(3880)}
        H[side] = rows
    z = set(read(hit['paired_Z'])['Z'])
    assert len(z) == 48 and sorted(x & z) == hit['overlap'] == [811]
    assert all(len(r & x) % 2 == 0 for r in H['Z'])
    assert all(len(r & z) % 2 == 0 for r in H['X'])
    assert rank(H['X'] + [x]) == rank(H['Z'] + [z]) == 1454

    def image(j, a):
        return frozenset(485 * ((q // 485 + 2 * j) % 8) +
                         (pow(216, j, 485) * (q % 485) + 5 * a) % 485 for q in x)

    images = {(j, a): image(j, a) for j in range(4) for a in range(97)}
    assert {key for key, s in images.items() if s == x} == {(0, 0), (2, 35)}
    assert len(set(images.values())) == 194
    print('APM X support: weight 40, zero syndrome, rank 1453 -> 1454, overlap {811}, 194 images.')
    return len(x), len(z)


if __name__ == '__main__':
    record = coverage()
    upper_x, upper_z = witness()
    lower = record['weight'] + 2
    assert lower == record['lower'] == upper_x == 40
    table = read('results.json')
    assert table['APM'] == dict(section='2.9.2', J=3, L=8, p=97, n=3880, k=3880-2*1453,
                                maximum_delay=30, W=38, logical_weight=upper_x, d=upper_x,
                                d_X=upper_x, d_Z_lower=lower, d_Z_upper=upper_z,
                                rotation_invariant_minimum=48, orbit_size_S40=194)
    assert table['CPM'] == dict(section='2.9.1', J=4, L=10, p=199, n=3980, k=3980-2*1589,
                                maximum_delay=51, W=44, logical_weight=84,
                                d_lower=read('evidence/ring44.json')['lower'], d_upper=84,
                                sector_exchange=True)
    print('Given the archived exclusions, Table 4 gives d = d_X = 40 and 40 <= d_Z <= 48 for APM.')
