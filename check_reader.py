"""Independent cross-checks starting from the two public APM matrices and timing rows."""
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path

if not __debug__:
    raise RuntimeError('Enable Python assertions')
D = 12288
ROOT = Path(__file__).resolve().parent
E = ROOT/'evidence'

def read(name):
    return json.loads((E/name).read_bytes())

def frontier(H,side):
    # The archived APM recursion orders children by the stored row, not by column ID.
    checks = H['Z' if side=='X' else 'X']
    incidence, stabilizers = [[set() for _ in range(3880)] for _ in range(2)]
    for rows,table in [(checks,incidence),(H[side],stabilizers)]:
        for i,row in enumerate(rows):
            for v in row:
                table[v].add(i)
    counts = [0]*8
    hashes = [hashlib.sha256() for _ in counts]

    def visit(path,odd,blocked):
        depth = len(path)
        if depth>=5:
            counts[depth]+=1
            hashes[depth].update((' '.join(map(str,path))+' \n').encode())
        if depth==7:
            return
        assert odd and len(odd)<=depth+2
        if any(blocked.issuperset(checks[i]) for i in odd):
            return
        for q in checks[min(odd)]:
            if q in blocked or (depth>=4 and any(sum(i in stabilizers[v] for v in path)>=4
                                                 for i in stabilizers[q])):
                continue
            blocked.add(q)
            visit(path+(q,),odd^incidence[q],blocked.copy())

    orbit = [(v//485%2)*485+v%5 for v in range(3880)]
    for q in sorted(set(orbit)):
        visit((q,),incidence[q],{q}|{v for v,r in enumerate(orbit) if r<q})
    return {i:[counts[i],hashes[i].hexdigest()] for i in range(5,8)}

def row_cases():
    for n in range(1,5):
        for z in itertools.product((0,1,-1,D,-D,5*D,-5*D),repeat=n):
            for parity in range(2):
                def dp(force):
                    a,b=0,math.inf
                    for j,c in enumerate(z):
                        a,b=(b+c,a+c) if j==force else (min(a,b+c),min(b,a+c))
                    return (a,b)[parity]
                best=dp(None)
                excess=[dp(i)-best for i in range(n)]
                yield z,parity,best,excess

def check_rows():
    count=0
    for z,p,best,excess in row_cases():
        candidates=[(sum(x*c for x,c in zip(bits,z)),bits)
                    for bits in itertools.product((0,1),repeat=len(z)) if sum(bits)%2==p]
        assert min(c for c,_ in candidates)==best
        for i,e in enumerate(excess):
            assert min((c for c,b in candidates if b[i]),default=math.inf)==best+e
        count+=1
    assert count==read('rows.json')['cases']==5600
    print('Row minima and forced-one costs: 5600 cases, DP versus enumeration.',flush=True)

def main():
    H={s:[list(map(int,r.split())) for r in (ROOT/f'code-H{s}.txt').read_text().splitlines()]
       for s in 'XZ'}
    checks=read('checks.json')
    assert [sum(group) for group in zip(*(x[-1] for x in checks['records']))]==checks['totals']==[167,104,104]
    h=hashlib.sha256((E/'spatial_adaptive.cpp').read_bytes()).hexdigest()
    assert checks['source']==read('rows.json')['source']==read('summary.json')['source']==h
    for side,n in zip('XZ',[6421,6339]):
        f=frontier(H,side)
        assert f[5][0]==n
        for w,depth in [(32,6),(34,6),(36,7),(38,7),(40,7),(42,7)]:
            assert f[depth]==checks['fr'][side+str(w)]
        for name,depth in [('../weight32.json',6),('pass34.json',6),('result36.json',7),('result38.json',7)]:
            assert f[depth]==read(name)['boundary'][side]
        print('APM',side,'depth 5 count, depths 6 and 7 ordered digests:',[v[0] for v in f.values()],flush=True)
    check_rows()
    with (ROOT/'comparison.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    assert [int(r['nodes']) for r in rows]==[32708140,1311201,2414,1046,942,295863280,12369479,16052,6200,5792]
    assert [float(r['median_ms']) for r in rows]==[510.314,21.0535,.246416,.101191,.0902856,4635.33,191.951,2.91188,.820364,.753265]
    for r in rows:
        assert int(r['roots'])==(3980 if r['mode']=='0' else 20)
        for k in ['repeats_1_2_3','CPU_ms_1_2_3']:
            assert len(r[k].split())==3 and all(0<float(x)<math.inf for x in r[k].split())

if __name__=='__main__':
    main()
