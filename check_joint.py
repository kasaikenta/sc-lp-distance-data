"""Exact checks for the 13-point example in Appendix C.2. No code or search inputs."""
from itertools import combinations
from fractions import Fraction
if not __debug__:
    raise RuntimeError("Run with assertions enabled.")
def subsets(A):
    return (frozenset(Y) for k in range(len(A)+1) for Y in combinations(sorted(A), k))
a,b,c = [[letter+str(i) for i in range(1,5)] for letter in 'abc']
V = set(a+b+c+['t'])
odd = [{u:v for u,v in ((i,2),(j,2))} for i,j in list(zip(a,b))+list(zip(a,c))]
E = dict(zip(a,(-2,-2,-2,2)))
F = {a[3]:-3,'t':3}
rows = odd + [E,F]
D,price,capacity = 2,1,1
assert all(sum(row.get(v,0) for row in rows)==D+price*(v in F) for v in V)
def bmin(row,s):
    return min(sum(row[x] for x in U) for U in subsets(row) if len(U)%2 == s)
mins = [bmin(row,int(i<8)) for i,row in enumerate(rows)]
assert mins==[2]*8+[-4,0]
dual = Fraction(sum(mins)-price*capacity,D)
def parity(S):
    return all(len(S & row.keys())%2 == (i<8) for i,row in enumerate(rows))
def weaker(S):
    return all(S & row.keys() for row in odd) and all(len(S & row.keys())!=1 for row in (E,F))
def prefix(S):
    return len(S & F.keys())<=capacity
A = set(a+['t'])
B = set(a[:3]+[b[3],c[3]])
C = set(a[:2]+b[2:]+c[2:])
assert parity(A) and not prefix(A) and len(A)==5
assert weaker(B) and prefix(B) and not parity(B) and len(B)==5
assert parity(C) and prefix(C) and len(C)==6
# The mean is in each local hull by construction.
mean = {v:Fraction(int(v in A)+int(v in C),2) for v in V}
assert sum(mean[v] for v in F)==capacity and sum(mean.values())==dual==Fraction(11,2)
feasible = [T for T in subsets(V) if prefix(T) and parity(T)]
assert min(map(len,feasible))==6
print('Residual example verified over 8192 subsets. Dual = LP = 11/2, integer minimum = 6.')
