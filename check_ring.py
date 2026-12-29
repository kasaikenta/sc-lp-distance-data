"""Reproduce §§2.1–2.4 and Appendix A.2 using the published arrays. Python 3.10+.
Run python3 -B check_ring.py to reproduce Table 1.
This finite arithmetic check neither searches for logical operators nor reads job records.
"""
from pathlib import Path
from itertools import combinations
from collections import Counter
from math import gcd
import ast, json

if not __debug__:
    raise RuntimeError("Run with Python assertions enabled")
root = Path(__file__).resolve().parent
F = [list(map(int, r.split())) for r in (root / 'code.cpm').read_text().splitlines()[2:]]
aff = json.loads((root / 'code.json').read_text())
A, B = aff['a'], aff['b']

def width(residues, p):
    z = sorted(set(residues))
    s = p - max(y-x for x,y in zip(z, z[1:]+[z[0]+p]))
    # An arc of minimum width can start at an occupied position.
    assert s == min(max((x-start)%p for x in z) for start in z)
    return s

def bound(L, p, lam, expected):
    values = {}
    for t in range(1,p):
        if gcd(t,p) != 1:
            continue
        values[t] = max(width([(t*(x-y))%p for x,y in zip(a,b)],p)
                        for a,b in combinations(L,2))
    b = min(values.values())
    assert b == values[lam%p] == expected
    print('p', p, 'units', len(values), 'b', b, 'delay at least', (b+1)//2,
          'three-section threshold', p//3)

def check_design(p,m,L,U,V,lam,r,u,target):
    # U,V give multipliers and constants modulo p*m. Use the same u in both sectors.
    D = [[(lam*x+r[i]-u[c])%p for c,x in enumerate(row)] for i,row in enumerate(L)]
    assert max(map(max,D)) == target and 3*target <= p
    for i,row in enumerate(D):
        for c,d in enumerate(row):
            assert (pow(lam,-1,p)*(d-r[i]+u[c]))%p == V[i][c]%p
            assert U[i][c]%p == 1 and gcd(U[i][c],m) == 1
    J = len(D)//2
    for i in range(J):
        for j in range(J,2*J):
            counts = Counter()
            for c in range(len(D[i])):
                a = U[j][c]*pow(U[i][c],-1,m)%m
                counts[D[j][c]-D[i][c],a,(V[j][c]-a*V[i][c])%m] += 1
            assert all(v%2 == 0 for v in counts.values())
    return D

bound(F,199,-1,101)
assert len(F)==8 and all(len(row)==10 for row in F)
D = check_design(199,2,F,[[1]*10 for _ in F],F,-1,
                 [39,47,68,78,78,56,50,83],[32,24,13,39,37,0,16,38,0,33],51)
assert D == json.loads((root/'delays-199.json').read_text())
sheet_ones = [set(),{1,4,6,9},{3,4,6,9},{4,7},{2,5},{2,4,5,7},{3,4},{1,4}]
for row,ones in zip(F,sheet_ones):
    assert {c for c,f in enumerate(row) if f%2} == ones
for n,(c,d) in enumerate([(0,3),(1,6),(2,5),(4,7),(8,9)]):
    for k in (c,d):
        assert D[4][k]-D[0][k] == [39,20,-26,49,-6][n]
        assert (F[4][k]-F[0][k])%2 == int(n==2)

bound(B,97,13,59)
assert len(A)==len(B)==6 and all(len(row)==8 for row in A+B)
D = check_design(97,5,B,A,B,13,[0,47,43,51,47,0],[-v for v in (5,22,30,16,25,0,3,17)],30)
assert D == json.loads((root/'delays-97.json').read_text())
# The Typst phase map embeds the same 6-by-8 array.
figure = (root/'matrices-3880.typ').read_text().split('#let D = ')[1].split('#let at')[0]
assert D == [list(row) for row in ast.literal_eval(figure)]
seeds = [(0,0,1,4,2,4),(93,32,4,0,2,0),(50,85,2,0,4,1),
         (34,69,2,0,4,0),(87,26,4,0,3,2),(22,22,1,4,3,4)]
for i,(l0,l1,a1,b1,alpha,beta) in enumerate(seeds):
    for c,initial in enumerate(((l0,1,0),(l1,a1,b1))):
        l,a,b = initial
        for j in range(c,8,2):
            assert (B[i][j]%97,A[i][j]%5,B[i][j]%5) == (l,a,b)
            l,a,b = 22*l%97, alpha*a%5, (alpha*b+beta)%5
        assert (l,a,b)==initial

# [5], arXiv:2612.42953v1, Examples 3 and 8, Figs. 1 and 2, first coordinates.
S = [[n*pow(27,j,73)%73 for n in pair for j in range(4)]
     for pair in zip((0,1,30,17,36,51),(0,15,34,21,50,51))]
bound(S,73,6,49)
print('Verified both constructions and the three row-difference bounds.')
