"""Check the displayed examples and witnesses. No distance search or job controls."""
from pathlib import Path
import json, math
from collections import Counter
from reproduce import rank
if not __debug__: raise RuntimeError('Enable Python assertions')
def read(name):
    return Path(name).read_text(encoding='utf-8')
def rows(name):
    return [frozenset(map(int,line.split())) for line in read(name).splitlines()]
E = json.loads(read('labels.json'))['E']
def limits(h):
    a=[[x+t for x,t in zip(col,h)] for col in zip(*E[:4])]
    return list(map(min,a)), list(map(max,a))
lo,hi=limits([0,-6,-13,-24])
alt,_=limits([0,0,-17,-27])
width=[y-x for x,y in zip(lo,hi)]
assert max(width)==54 and sum(width)==377
assert [x-y for x,y in zip(alt,lo)]==[-3,6,-4,-3,-3,0,-3,-3,0,-4]
assert min(lo)==-36 and max(lo)==0
assert all(-26<=x<=65 for row in E[4:] for x in row)
labels=json.loads(read('labels.json'))
assert list(map(int,read('coeff.txt').split()))==sum(E+labels['B'],[])
for i in range(4):
    for j in range(4,8):
        groups=Counter((E[i][c]-E[j][c],labels['B'][i][c]^labels['B'][j][c]) for c in range(10))
        assert all(v%2==0 for v in groups.values())
H={h:rows('H'+h+'-199.txt') for h in 'XZ'}
perm=[8,7,9,4,3,6,5,1,0,2]
a=[0,25,-4,26,26,-34,-34,25,0,-4]
flip=[0,0,0,1,1,0,0,0,0,0]
def exchange(q):
    c=q%20//2
    return 20*((a[c]-q//20)%199)+2*perm[c]+(q%2^flip[c])
assert all(exchange(exchange(q))==q for q in range(3980))
assert {frozenset(map(exchange,r)) for r in H['X']}==set(H['Z'])
pair=json.loads(read('pair.json'))
for h in 'XZ':
    assert rank(H[h])==1589 and rank(H[h]+[pair[h]['physical']])==1590
assert 811 in rows('block-HZ-199.txt')[80]
assert 1032 in rows('code-HZ.txt')[228]
assert 228*13%97==(8-51)%97
print('CPM window offsets, root count, CSS pairing, involution, ranks and Z examples verified')
def g(q):
    u=q%485
    return (q//485+2)%8*485+(216*u)%485
assert 216%97==22 and 216%5==1
def shift(S,j):
    return {(q//485)*485+(q%485+5*j)%485 for q in S}
def expand(I):
    v=set(I); out=set()
    for _ in range(4):
        out.update(v)
        v=set(map(g,v))
    assert len(out)==48 and v==set(I)
    return out
H={h:rows('code-H'+h+'.txt') for h in 'XZ'}
for h in 'XZ':
    assert {frozenset(map(g,r)) for r in H[h]}==set(H[h])
    assert {frozenset(shift(r,1)) for r in H[h]}==set(H[h])
I=json.loads(read('evidence/orbits-X.json'))
assert len(I)==2
Zs=json.loads(read('evidence/orbits-Z.json'))
assert len(Zs)==1
X,X2=map(expand,I)
Z=expand(Zs[0])
if X!=set(json.loads(read('upper48.json'))['X']):X,X2=X2,X
assert X==set(json.loads(read('upper48.json'))['X']) and Z==set(json.loads(read('upper48.json'))['Z'])
assert rank(H['X']+[X^X2])==1453
for h,S in [('X',X),('Z',Z)]:
    assert rank(H[h]+[shift(S,j) for j in range(97)])==1549
assert not X&Z and X&shift(Z,8)=={1342}
f=sum((len(X&shift(Z,j))%2)<<j for j in range(97))
x=(1<<97)+1
while f:
    if x.bit_length()<f.bit_length(): x,f=f,x
    x^=f<<(x.bit_length()-f.bit_length())
    if not x: x,f=f,0
assert x==3 and math.gcd(40,388)==4
print('APM rotations, recorded rotation-invariant supports, translated ranks, intersection and gcd verified')
for k in ('ring44','pass34','result36'):
    r=json.loads(read('evidence/'+k+'.json'))
    assert r['lower']=={'ring44':46,'pass34':36,'result36':38}[k]
print('Earlier cutoffs through APM weight 36 and CPM weight 44 verified. Historical traversals were not repeated.')
