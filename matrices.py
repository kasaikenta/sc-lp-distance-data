"""Recreate and check the physical matrices. No external packages."""
import json, hashlib
from pathlib import Path
from itertools import combinations,permutations
from collections import Counter

def require(cond):
    if not cond:
        raise ValueError('verification failed')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

data=json.loads(Path('labels.json').read_text())
E,B=data['E'],data['B']
require([int(t) for t in Path('coeff.txt').read_text().split()]==sum(E+B,[]))
require(all(len(r)==10 for r in E+B) and len(E)==len(B)==8)
require(set(sum(B,[]))=={0,1})
require(all(max(r)-min(r)<=90 for r in E))
for i in range(4):
    for j in range(4,8):
        pairs=Counter((x-y,b^d) for x,y,b,d in zip(E[i],E[j],B[i],B[j]))
        require(all(v%2==0 for v in pairs.values()))
for c in range(10):
    e=[E[i][c]+z for i,z in enumerate([0,0,-17,-27])]
    require(max(e)-min(e)<=51)

def echelon(rows):
    basis={}
    for row in rows:
        x=sum(1<<q for q in row)
        while x:
            k=x.bit_length()
            if k not in basis:
                basis[k]=x
                break
            x^=basis[k]
    return basis

def girth(rows):
    graph={}
    for r in rows:
        for a,b in combinations(r,2):
            require(b not in graph.setdefault(a,set()))
            graph[a].add(b)
            graph.setdefault(b,set()).add(a)
    for r in rows:
        for a,b in combinations(r,2):
            if (graph[a]&graph[b])-set(r):
                return 6
    raise ValueError('no six-cycle')

def build(P,write=True):
    n=20*P
    def index(t,c,s):
        return 20*(t%P)+2*c+s
    def row(i,u,s):
        return tuple(sorted(index(u-E[i][c],c,s^B[i][c]) for c in range(10)))
    pi=[8,7,9,4,3,6,5,1,0,2]
    a=[0,25,-4,26,26,-34,-34,25,0,-4]
    flips=[0,0,0,1,1,0,0,0,0,0]
    dual=[index(-t+a[c],pi[c],s^flips[c]) for t in range(P) for c in range(10) for s in range(2)]
    require(len(set(dual))==n)
    out=dict(n=n,P=P,labels=sha('labels.json'),css=True,swap=True,degree=4,check_weight=10,
             max_combined_degree=8)
    H=[]
    for b,side in enumerate('XZ'):
        # Group row phases by the first qubit phase, so all delays are in [0,90].
        h=[row(i,t+max(E[i]),s) for t in range(P) for i in range(4*b,4*b+4) for s in range(2)]
        text=''.join(' '.join(map(str,r))+'\n' for r in h)
        p=Path(f'H{side}-{P}.txt')
        if write:
            p.write_text(text)
        require(p.read_text()==text)
        h=[tuple(map(int,r.split())) for r in p.read_text().splitlines()]
        H.append(h)
        sectors=3
        offsets=[32,24,13,39,37,0,16,38,0,33]
        lifted=[[v+offsets[c] for c,v in enumerate(r)] for r in E]
        require(all(max(r)-min(r)<=51 for r in lifted))
        out['column_offsets']=offsets
        crosses=0
        for j,r in enumerate(h):
            require(len(set(r))==10)
            i=4*b+j%8//2
            u=(j//8+max(E[i])-max(lifted[i]))%P
            phases=[(q//20-offsets[q%20//2])%P for q in r]
            require(all((v-u)%P<=51 for v in phases))
            times={(v*sectors//P-u*sectors//P)%sectors for v in phases}
            require(times<={0,1})
            crosses+=int(1 in times)
        require(crosses>0)
        require(set(q for j,r in enumerate(h) if j%8<2 for q in r)==set(range(n)))
        deg=Counter(q for r in h for q in r)
        require(set(deg.values())=={4} and len(deg)==n)
        seen=set(h)
        require(all(tuple(sorted((v+20)%n for v in r)) in seen for r in h))
        out[side]=dict(sha256=sha(p),girth=girth(h),rank=len(echelon(h)),sections=sectors,crossing_rows=crosses)
    for b in (0,1):
        require(set(tuple(sorted(dual[v] for v in r)) for r in H[b])==set(H[1-b]))
    sets=[set() for _ in range(n)]
    for j,r in enumerate(H[0]):
        for v in r:
            sets[v].add(j)
    for r in H[1]:
        odd=set()
        for v in r:
            odd^=sets[v]
        require(not odd)
    for b,side in enumerate('XZ'):
        cols=([0,1,6,7,8] if b==0 else [0,1,5,7,8])
        w=set()
        for c in cols:
            for perm in permutations([j for j in cols if j!=c]):
                t=s=0
                for i,j in enumerate(perm,4*(1-b)):
                    t+=E[i][j]
                    s^=B[i][j]
                w^={index(t,c,s)}
        require(len(w)==84 and all(len(w.intersection(r))%2==0 for r in H[1-b]))
        aug=len(echelon(H[b]+[w]))
        require(aug==out[side]['rank']+1)
        out[side].update(upper=len(w),support=sorted(w),augmented_rank=aug)
    k=n-out['X']['rank']-out['Z']['rank']
    require(5*k>=n)
    out.update(k=k,rate=k/n)
    p=Path(f'parameters-{P}.json')
    if write:
        p.write_text(json.dumps(out,indent=2)+'\n')
    require(json.loads(p.read_text())==out)
    print(P,n,k,k/n,out['X']['rank'],out['Z']['rank'])
    return out

if __name__=='__main__':
    for P in (199,):
        build(P)
