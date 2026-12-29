"""Certify two weight-84 logicals using separate anticommuting partners."""
import json
from itertools import combinations, permutations
from pathlib import Path
from collections import Counter

def require(b):
    if not b:raise RuntimeError('logical witness failed')
def rows(s):
    return [set(map(int,line.split())) for line in Path('H'+s+'-199.txt').read_text().splitlines()]
def term(u,c):
    return 20*(u%199)+2*c+u%2

def prove():
    h={s:rows(s) for s in 'XZ'}
    cp=Path('code.cpm').read_text().splitlines()
    require(cp[:2]==['CPM_CSS_V1','sc 398 10 4 4'])
    F=[list(map(int,r.split())) for r in cp[2:]]
    candidates={'X':[],'Z':[]}; report={}
    for s,opp,b in [('X','Z',4),('Z','X',0)]:
        check=F[b:b+4]
        expected={frozenset(term(v-f,c) for c,f in enumerate(r)) for r in check for v in range(398)}
        require(len(expected)==len(h[opp])==1592 and expected==set(map(frozenset,h[opp])))
        hist=Counter()
        for C in combinations(range(10),5):
            w=set()
            for c in C:
                for p in permutations(x for x in C if x!=c):
                    u=sum(r[x] for r,x in zip(check,p))
                    w.symmetric_difference_update([term(u,c)])
            hist[len(w)]+=1
            candidates[s].append((len(w),C,w))
        require(sum(hist.values())==252 and min(hist)==84)
        report[s]={'histogram':dict(sorted(hist.items()))}
    for s,t in [('X','Z'),('Z','X')]:
        n,C,x=min(candidates[s])
        require(n==84 and all(len(x&r)%2==0 for r in h[t]))
        for wt,D,y in sorted(candidates[t]):
            for shift in range(398):
                z={20*((q//20+shift)%199)+q%20//2*2+((q+shift)%2) for q in y}
                if len(x&z)==1:break
            if len(x&z)==1:break
        require(len(x&z)==1 and len(z)==wt)
        require(all(len(z&r)%2==0 for r in h[s]))
        report[s].update(columns=C,physical=sorted(x),weight=n,syndrome=0,intersection=sorted(x&z),
                         partner=dict(side=t,columns=D,shift=shift,physical=sorted(z),weight=wt,syndrome=0))
    report.update(upper=84,n=3980)
    return json.dumps(report,indent=2)+'\n'
if __name__=='__main__':
    data=prove()
    p=Path('pair.json')
    if not p.exists():p.write_text(data)
    require(p.read_text()==data)
    a=json.loads(data)
    for s in 'XZ':
        v=a[s]
        print('PASS',s,v['columns'],v['partner']['columns'],v['partner']['weight'],v['partner']['shift'],v['intersection'])
