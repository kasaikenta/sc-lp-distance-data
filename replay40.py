"""Replay the APM search boundaries, eight controls and the X hit in Appendix F.2."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

from evidence import search

if not __debug__:
    raise RuntimeError('Enable Python assertions')

ROOT = Path(__file__).resolve().parent
E = ROOT / 'evidence'
C, H = search.data()
summary = json.loads((E / 'result38.json').read_bytes())
witness = json.loads((ROOT / 'witness40.json').read_bytes())


def inputs(i, w):
    side = 'XZ'[i % 2]
    return search.encode(H, search.order(C, side), 97, w, side, 5,
                         7919 * (i // 2) % 192000, 192000, 7)


def compile_cpp(src, exe):
    subprocess.run([os.environ.get('CXX', 'c++'), '-O3', '-std=c++17', src, '-o', exe],
                   check=True)


def replay(row, w, exe):
    i, visits, owned, frontier, roots, _, support = row
    r = json.loads(subprocess.check_output([exe], input=inputs(i, w)))
    assert r['status'] == ('witness' if w == 40 else 'partition_complete')
    assert [r['nodes'], r['owned'], r['frontier'], r['roots']] == [visits, owned, frontier, roots]
    assert sorted(r['support']) == sorted(support)
    print('W', w, 'unit', i, 'visits', visits, r['status'], flush=True)


def check_paths(base):
    # Stop before partition assignment and emit all paths in traversal order.
    old = 'if(d==depth){if((fr++%parts)!=shard)return false;owned++;}'
    new = r"""if(d==depth){
        for(int j=0;j<7;j++) cerr << chosen[j] << ' ';
        cerr << '\n'; fr++; return false;
    }"""
    for source in ['spatial.cpp', 'spatial_mp.cpp', 'spatial_adaptive.cpp', 'spatial_bound.cpp']:
        code = (E / source).read_text()
        assert code.count(old) == 1
        test = base / 'paths.cpp'
        test.write_text(code.replace(old, new))
        compile_cpp(test, base / 'paths')
        for j, side in enumerate('XZ'):
            result = subprocess.run([base / 'paths'], input=inputs(j, 38), capture_output=True, check=True)
            count, digest = summary['boundary'][side]
            assert result.stderr.count(b'\n') == json.loads(result.stdout)['frontier'] == count
            assert hashlib.sha256(result.stderr).hexdigest() == digest
            print(source, side, count, 'ordered paths verified', flush=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as work:
        base = Path(work)
        check_paths(base)
        # Use the original sources without instrumentation for the actual searches.
        compile_cpp(E / 'spatial_bound.cpp', base / 'bound')
        for row in summary['replayed']:
            replay(row, 38, base / 'bound')
        compile_cpp(E / 'spatial_adaptive.cpp', base / 'adaptive')
        assert sorted(witness['record'][-1]) == witness['support']
        replay(witness['record'], 40, base / 'adaptive')
