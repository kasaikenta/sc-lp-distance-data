"""Verify published data in a temporary directory, without any search replay."""
import csv
import gzip
import hashlib
import json
import math
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
base = Path(__file__).resolve().parent
def digest(data):
    return hashlib.sha256(data).hexdigest()

def check_early(root):
    # Weight 30 uses a single ASCII header and the same tail as weight 32.
    from evidence.search import data, order, encode
    config, matrices = data()
    for h in "XZ":
        tail = (root / f"weight32-{h}.txt").read_bytes()
        msg = encode(matrices, order(config, h), 97, 30, h, 5, 0, 1440, 5)
        assert msg.split(b'\n',1)[1] == tail
        assert (root / f'code-H{h}.txt').read_bytes() == (root / f'evidence/H{h}.txt').read_bytes()
    assert (root/'code.json').read_bytes() == (root/'evidence/code.json').read_bytes()
    assert (root/'upper48.json').read_bytes() == (root/'evidence/upper48.json').read_bytes()
    with gzip.open(root/'evidence/w30.jsonl.gz') as stream:
        it = (json.loads(t) for t in stream)
        for h, count in [('X',6421),('Z',6339)]:
            tail = (root/f'weight32-{h}.txt').read_bytes()
            for j in range(1440):
                a = next(it)
                assert (a['side'],a['shard'],a['shards'],a['W'],a['mode'],a['depth'])==(h,j,1440,30,5,5)
                assert a['status']=='partition_complete' and not a['support'] and not a['trace']
                assert a['roots']==10 and a['frontier']==count and a['owned']==len(range(j,count,1440))
                assert a['input_sha256']==digest(f'3880 97 30 5 {j} 1440 5 0\n'.encode()+tail)
        assert next(it,None) is None
    s=json.loads((root/'weight32.json').read_bytes())
    assert s['w']==32 and s['lower']==34 and len(s['records'])==s['completed']==19200
    assert sum(row[1] for row in s['records'])==s['nodes']==103913201448
    for f,expected in s['files'].items():
        assert digest((root/f).read_bytes()) == expected
    for h in 'XZ':
        assert digest((root/f'code-H{h}.txt').read_bytes())==s['inputs'][f'H{h}.txt']
    assert math.gcd(7919,9600)==1
    for j,(i,n,owned,f,k,ms,z) in enumerate(s['records']):
        assert i==j and f==(39511,38341)[i%2] and k==10 and not z and ms>=0
        assert n>=owned==len(range(7919*(i//2)%9600,f,9600))
    print("APM 30 and 32: 2880 and 19200 records, all sectors and residues accounted for.",flush=True)
    with (root/'comparison.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    assert [(int(t['W']),int(t['mode'])) for t in rows]==[(w,m) for w in (8,10) for m in range(5)]
    for row in rows:
        assert statistics.median(map(float,row['CPU_ms_1_2_3'].split()))==float(row['median_ms'])
    print("CPM: ten timing medians verified.",flush=True)

def main():
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)
        lines=(base/'SHA256SUMS').read_text().splitlines()
        for line in lines:
            h,name=line.split('  ',1)
            assert not Path(name).is_absolute() and '..' not in Path(name).parts
            p=base/name
            assert digest(p.read_bytes())==h,name
            (root/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(p,root/name)
        print('Verified',len(lines),'SHA-256 digests.',flush=True)
        check_early(root)
        for script in ('check_inputs','from_compact','reproduce','check_paper','check_joint','check_evidence','check_reader','check_ring','check_distance40'):
            run=subprocess.run([sys.executable,'-B',script+'.py'],cwd=root,check=True,
                               stdout=subprocess.PIPE if script=='reproduce' else None)
            if script=='reproduce':
                assert run.stdout==(root/'checks.txt').read_bytes()
        print('All checks passed. No full distance search was rerun.')
if __name__=='__main__':
    main()
