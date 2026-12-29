"""Rebuild H, its phase blocks and Phi from the two short input tables, in Python 3.10+."""
from pathlib import Path
from collections import Counter
import json, re, sys
if not __debug__: raise RuntimeError("Enable assertions for verification")
def material(file):
    return Path(file).read_text(encoding="utf8")
def numbers(text):
    return [int(x) for x in re.findall(r'-?\d+',text)]
def compare(rows,file):
    assert len(rows)>0 and all(len(row)==len(set(row)) for row in rows)
    b=''.join(' '.join(map(str,sorted(row)))+'\n' for row in rows).encode()
    assert b==Path(file).read_bytes(),file
def build(p,m,J,L,a,b,D):
    N=p*m
    for side,h in enumerate('XZ'):
        types=range(J*side,J*(side+1))
        H=[[]for _ in range(N*J)]
        raw=[[]for _ in range(N*J)]
        phase_blocks={}
        md={}
        for i in types:
            for c in range(L):
                d=D[i][c]
                for s in range(m):
                    sh=(a[i][c]*s+b[i][c])%m
                    md.setdefault(d,set()).add(((i%J)*m+sh,c*m+s))
                for z in range(N):
                    y=(a[i][c]*z+b[i][c])%N
                    H[(i%J)*N+y].append(c*N+z)
                    if p==199:
                        raw[8*((y-max(E[i]))%199)+2*(i%4)+y%2].append(20*(z%199)+2*c+z%2)
                        x,tau=(u[c]-z)%p,(r[i]-y)%p
                    else:
                        x,tau=(13*z-C[c])%p,(13*y+R[i])%p
                    assert (tau-x)%p==d
                    phase_blocks.setdefault((tau,x),set()).add(((i%J)*m+y%m,c*m+z%m))
        if p==199:
            compare(H,'block-H'+h+'-199.txt')
            compare(raw,'H'+h+'-199.txt')
        else: compare(H,'code-H'+h+'.txt')
        assert sum(map(len,phase_blocks.values()))==J*L*N
        assert len(phase_blocks)==p*len(md)
        rows=[]
        for tau in range(p):
            row=[]
            for x in range(p):
                block=phase_blocks.get((tau,x),set())
                assert block==md.get((tau-x)%p,set())
                row.append(int(bool(block)))
            rows.append(','.join(map(str,row)))
        if h=='X':
            if p==199:
                assert 811 in H[643] and len(phase_blocks[1,197])==2 and D[1][2]==3
            else:
                assert 1032 in H[353] and len(phase_blocks[30,0])==15
        elif p==199:
            assert 811 in H[80] and len(phase_blocks[197,197])==10
        else:
            assert 1032 in H[228] and (8,0) in phase_blocks
        path=Path(f'Phi-{h}-{N*L}.csv')
        data=('\n'.join(rows)+'\n').encode()
        if '--write' in sys.argv:path.write_bytes(data)
        assert path.read_bytes()==data
        print(N*L,h,'rows',len(H),'ones',J*L*N,'occupied blocks',len(phase_blocks))
F=[numbers(row) for row in material('code.cpm').splitlines()[2:]]
aff=json.loads(material('code.json'))
a,b=aff['a'],aff['b']
u=[32,24,13,39,37,0,16,38,0,33]
R=[0,47,43,51,47,0]
C=[5,22,30,16,25,0,3,17]
E=[[(f+99)%199-99 for f in row]for row in F]
r=[max(x+y for x,y in zip(row,u))for row in E]
D=[[r[i]-v-u[c] for c,v in enumerate(row)]for i,row in enumerate(E)]
assert min(map(min,D))==0 and max(map(max,D))==51
assert D==json.loads(material('delays-199.json'))
assert json.loads(material('labels.json'))=={'E':E,'B':[[f%2 for f in row]for row in F]}
build(199,2,4,10,[[1]*10 for _ in range(8)],F,D)
assert all(v%97==1 and v%5!=0 for row in a for v in row)
D=[[(13*x+R[i]+C[c])%97 for c,x in enumerate(row)]for i,row in enumerate(b)]
assert max(map(max,D))==30 and D==json.loads(material('delays-97.json'))
for i in range(3):
    for j in range(3,6):
        matches=Counter()
        for c in range(8):
            k=a[j][c]*pow(a[i][c],-1,5)%5
            matches[D[j][c]-D[i][c],k,(b[j][c]-k*b[i][c])%5]+=1
        assert all(v%2==0 for v in matches.values())
for i in range(6):
    for c in range(8):
        t=(c+2)%8
        assert (b[i][t]-22*b[i][c])%97==0
        assert (a[i][t]-a[i][2]*a[i][c])%5==0
        assert (b[i][t]-a[i][2]*b[i][c]-b[i][2])%5==0
build(97,5,3,8,a,b,D)
print('Compact arrays, binary matrices and phase maps agree.')
