"""Rebuild the distance inputs from the paper and test its upper bounds.

Python 3.10+, standard library. With --write only this file is needed.
The default mode checks the archived inputs and logical supports.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if not __debug__:
    raise RuntimeError("Enable Python assertions")

# Example 2. Phase and sheet shifts in each sector.
DELTA_X = (
    (0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
    (0, 184, 31, 169, 1, 34, 30, 189, 15, 14),
    (0, 30, 4, 29, 19, 60, 14, 1, 45, 183),
    (0, 19, 64, 187, 3, 78, 34, 188, 60, 33),
)
DELTA_Z = (
    (0, 19, 65, 0, 189, 65, 19, 189, 45, 45),
    (0, 0, 5, 187, 19, 19, 15, 5, 15, 187),
    (0, 174, 4, 173, 173, 34, 34, 174, 0, 4),
    (0, 46, 31, 31, 46, 60, 16, 16, 60, 0),
)
B_X = (
    (0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
    (0, 1, 0, 0, 1, 0, 1, 0, 0, 1),
    (0, 0, 0, 1, 1, 0, 1, 0, 0, 1),
    (0, 0, 0, 0, 1, 0, 0, 1, 0, 0),
)
B_Z = (
    (0, 0, 1, 0, 0, 1, 0, 0, 0, 0),
    (0, 0, 1, 0, 1, 1, 0, 1, 0, 0),
    (0, 0, 0, 1, 1, 0, 0, 0, 0, 0),
    (0, 1, 0, 0, 1, 0, 0, 0, 0, 0),
)

# Example 8. Columns xi, eta, a, b, alpha, beta in order of check type.
SEED_X = (
    (0, 0, 1, 4, 2, 4),
    (93, 32, 4, 0, 2, 0),
    (50, 85, 2, 0, 4, 1),
)
SEED_Z = (
    (34, 69, 2, 0, 4, 0),
    (87, 26, 4, 0, 3, 2),
    (22, 22, 1, 4, 3, 4),
)


def apm_row(seed):
    xi, eta, a, b, alpha, beta = seed
    # (Delta, A, B) in block columns 0 and 1, then step by two.
    row = [(xi, 1, 0), (eta, a, b)]
    for l in range(8):
        d, u, w = row[l]
        row.append((22*d % 97, alpha*u % 5, (alpha*w + beta) % 5))
    assert row[8:] == row[:2]
    return row[:8]


def expand(p, q, blocks, search=False):
    """Apply the phase and sheet maps, then choose an index order."""
    P = p*q
    rows = [[] for _ in range(P*len(blocks))]
    inv = pow(p, -1, q)
    for j, row in enumerate(blocks):
        offset = max((d + p//2) % p - p//2 for d, _, _ in row)
        for l, (d, a, b) in enumerate(row):
            for z in range(P):
                v, s = z % p, z % q
                t, h = (v+d) % p, (a*s+b) % q
                if search:
                    # CPM search order in Section 3.1.2.
                    index = 8*((t-offset) % p) + 2*j + h
                    col = 20*v + 2*l + s
                else:
                    y = t + p*((h-t)*inv % q)
                    index, col = j*P + y, l*P + z
                rows[index].append(col)
    assert all(len(set(r)) == len(r) == len(blocks[0]) for r in rows)
    return [sorted(r) for r in rows]


def matrices():
    out = {}
    for side, delta, shift, seed in [('X', DELTA_X, B_X, SEED_X), ('Z', DELTA_Z, B_Z, SEED_Z)]:
        cpm = [[(d, 1, b) for d, b in zip(ds, bs)] for ds, bs in zip(delta, shift)]
        out[f'block-H{side}-199.txt'] = expand(199, 2, cpm)
        out[f'H{side}-199.txt'] = expand(199, 2, cpm, search=True)
        out[f'code-H{side}.txt'] = expand(97, 5, [apm_row(r) for r in seed])
    return out


def rank(rows):
    pivots = {}
    for row in rows:
        v = sum(1 << i for i in row)
        while v:
            k = v.bit_length()
            if k not in pivots:
                pivots[k] = v
                break
            v ^= pivots[k]
    return len(pivots)


def check_logical(label, support, same, opposite, n, weight, expected_rank):
    points = set(support)
    assert len(points) == len(support) == weight and min(points) >= 0 and max(points) < n
    assert all(len(points.intersection(row)) % 2 == 0 for row in opposite)
    assert rank(same) == expected_rank and rank(same + [support]) == expected_rank + 1
    print(f"{label}: weight {weight}, zero syndrome, rank {expected_rank} -> {expected_rank+1}")


def check_witnesses(data):
    pair = json.loads((ROOT/'pair.json').read_text())
    for side, other in [('X', 'Z'), ('Z', 'X')]:
        check_logical('CPM '+side, pair[side]['physical'], data[f'H{side}-199.txt'],
                      data[f'H{other}-199.txt'], 3980, 84, 1589)
    x = json.loads((ROOT/'witness40.json').read_text())['support']
    z = json.loads((ROOT/'upper48.json').read_text())['Z']
    hx, hz = data['code-HX.txt'], data['code-HZ.txt']
    check_logical('APM X', x, hx, hz, 3880, 40, 1453)
    check_logical('APM Z', z, hz, hx, 3880, 48, 1453)
    assert set(x).intersection(z) == {811}
    print("APM intersection {811}. These witnesses give upper bounds only.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', type=Path, help="Write the six rebuilt matrices to a new directory and stop.")
    args = parser.parse_args()
    data = matrices()
    if args.write:
        args.write.mkdir(parents=True, exist_ok=False)
    for name, rows in data.items():
        raw = ''.join(' '.join(map(str, row)) + '\n' for row in rows).encode()
        if args.write:
            (args.write/name).write_bytes(raw)
        else:
            assert (ROOT/name).read_bytes() == raw, name
    if args.write:
        print("Wrote six matrices from the printed inputs.")
    else:
        print("All six files match the reconstructed matrices byte for byte.")
        check_witnesses(data)


if __name__ == '__main__':
    main()
