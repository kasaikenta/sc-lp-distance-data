"""Python 3.10+. Run in this folder to regenerate the matrices and vector plots."""
import json,hashlib,zlib,math
from pathlib import Path
from collections import Counter
from itertools import product

def require(ok):
    if not ok: raise ValueError("matrix verification failed")
def read(path):
    return json.loads(Path(path).read_text())
def vector(r):
    return sum(1<<x for x in r)
def rank(rows):
    piv={}
    for r in rows:
        x=vector(r)
        while x:
            i=x.bit_length()
            if i not in piv:
                piv[i]=x
                break
            x^=piv[i]
    return len(piv)
def data(rows):
    return ''.join(' '.join(map(str,r))+'\n' for r in rows).encode()
def verify(H,n,j,expected):
    for h,degree in zip("XZ",expected):
        rows=H[h]
        require(len(rows)*8==n*j and all(len(set(r))==len(r)==8 for r in rows))
        require(Counter(x for r in rows for x in r)==Counter({i:j for i in range(n)}))
        require(rank(rows)==degree)
    z=[vector(r) for r in H['Z']]
    for r in H['X']:
        a=vector(r)
        require(all((a&b).bit_count()%2==0 for b in z))
def girth8(rows,n):
    adj=[set()for _ in range(n)]
    for j,r in enumerate(rows):
        for x in r:adj[x].add(j)
    # No repeated row pair. The only triangles in the check graph come
    # from single columns. Two paths with nonadjacent ends certify an 8-cycle.
    N=[set.union(*(adj[x] for x in r))-{j} for j,r in enumerate(rows)]
    require(all(len(r)==16 for r in N))
    require(sum(len(r&N[k])for r in N for k in r)==6*n)
    require(any(len(r&N[k])>=2 for j,r in enumerate(N)for k in range(j) if k not in r))
def plot_cyclic(rows,side):
    # CRT block order. Thicken the marks for print, preserving their centres.
    cmd=['1 1 1 rg 0 0 3980 1592 re f']
    for i in range(4):
        for j in range(10):
            if (i+j)%2==0:cmd.append(f'.93 .96 .99 rg {398*j} {398*i} 398 398 re f')
    cmd.append('.56 .67 .75 RG 2 w')
    for i in range(11):cmd.append(f'{398*i} 0 m {398*i} 1592 l S')
    for i in range(5):cmd.append(f'0 {398*i} m 3980 {398*i} l S')
    for i,row in enumerate(rows):
        cmd.append('.06 .24 .44 rg' if (i//398)%2==0 else '.0 .45 .42 rg')
        for x in row:cmd.append(f'{x-1} {1590-i} 3 3 re')
        cmd.append('f')
    export('cyclic-'+side+'.pdf',zlib.compress('\n'.join(cmd).encode()),3982,1594)

def plot_affine(rows,side):
    # Original block order. Thicken the marks for print, preserving their centres.
    cmd=['1 1 1 rg 0 0 3880 1455 re f']
    for i in range(3):
        for j in range(8):
            if (i+j)%2==0:cmd.append(f'.93 .96 .99 rg {485*j} {485*i} 485 485 re f')
    cmd.append('.56 .67 .75 RG 2 w')
    for i in range(9):cmd.append(f'{485*i} 0 m {485*i} 1455 l S')
    for i in range(4):cmd.append(f'0 {485*i} m 3880 {485*i} l S')
    for i,row in enumerate(rows):
        cmd.append('.06 .24 .44 rg' if i<485 or i>=970 else '.0 .45 .42 rg')
        for x in row:cmd.append(f'{x-1} {1453-i} 3 3 re')
        cmd.append('f')
    export('affine-'+side+'.pdf',zlib.compress('\n'.join(cmd).encode()),3882,1457)

def export(filename,stream,width,height):
    objs=[b'<</Type/Catalog/Pages 2 0 R>>',b'<</Type/Pages/Kids[3 0 R]/Count 1>>',
          b'<</Type/Page/Parent 2 0 R/MediaBox[-1 -1 %d %d]/Resources<<>>/Contents 4 0 R>>'%(width-1,height-1),
          b'<</Filter/FlateDecode/Length %d>>\nstream\n'%len(stream)+stream+b'\nendstream']
    buf=b'%PDF-1.4\n';offset=[]
    for i,obj in enumerate(objs,1):
        offset.append(len(buf))
        buf+=b'%d 0 obj\n'%i+obj+b'\nendobj\n'
    at=len(buf);buf+=b'xref\n0 5\n0000000000 65535 f \n'
    for x in offset:buf+=b'%010d 00000 n \n'%x
    buf+=b'trailer\n<</Size 5/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n'%at
    Path(filename).write_bytes(buf)

D=((5,22,30,16,25,0,3,17),(0,0,0,0,27,19,30,30),(19,6,17,22,0,5,5,0),
   (13,0,8,13,22,27,30,25),(19,19,30,30,8,0,0,0),(0,17,17,3,30,5,16,30))
R=[0,47,43,51,47,0]
def affine(name):
    c=read(name+'.json');H={}
    for l,h in enumerate('XZ'):
        dots=set();rows=[[] for _ in range(1455)]
        for i,b in product(range(3*l,3*l+3),range(8)):
            L=(D[i][b]-R[i]-D[0][b])*pow(13,-1,97)%97
            for u in range(485):
                y=(c['a'][i][b]*u+c['b'][i][b])%485
                require(y%97==(u+L)%97)
                dots.add(((13*u-D[0][b])%97,(13*y+R[i])%97))
                rows[(i%3)*485+y].append(485*b+u)
        require(dots=={(t,(t+d)%97) for t in range(97) for r in D[3*l:3*l+3] for d in r})
        require(hashlib.sha256(data(rows)).hexdigest()==c['hashes']['H'+h+'.txt'])
        H[h]=rows
        girth8(rows,3880)
        if name=='code':plot_affine(rows,h)
        print('APM',h,rows[0],len(dots))
        Path(name+'-H'+h+'.txt').write_bytes(data(rows))
    verify(H,3880,3,[1453,1453])
    for side in 'XZ':
        V=read('upper48.json')[side]
        require(len(set(V))==len(V)==48 and rank(H[side]+[V])==1454)
        require(all(len(set(V)&set(r))%2==0 for r in H['Z' if side=='X' else 'X']))
    x=read('witness40.json')['support']
    require(len(set(x))==len(x)==40 and rank(H['X']+[x])==1454)
    require(all(len(set(x)&set(r))%2==0 for r in H['Z']))
    w=read('upper48.json')
    require(set(x)&set(w['Z'])=={811})
    print('APM X logical weight',len(x),'intersection with invariant Z',[811])
    require(set(w['X'])&{q//485*485+(q+40)%485 for q in w['Z']}=={1342})

def cyclic():
    from matrices import build,E,B
    from upper import prove
    require(prove()==Path('pair.json').read_text())
    build(199,write=False)
    S=[32,24,13,39,37,0,16,38,0,33]
    M=[max(x+y for x,y in zip(r,S)) for r in E]
    F=[list(map(int,r.split())) for r in Path('code.cpm').read_text().splitlines()[2:]]
    require(all(F[i][c]%199==E[i][c]%199 and F[i][c]%2==B[i][c] for i in range(8) for c in range(10)))
    D=[[M[i]-E[i][c]-S[c] for c in range(10)] for i in range(8)]
    print('CPM r',M,'D',D)
    require(max(map(max,D))==51 and min(map(min,D))==0)
    for h,side in enumerate('XZ'):
        file=Path('H'+side+'-199.txt')
        rows=[list(map(int,line.split())) for line in file.read_text().splitlines()]
        dots=set()
        qc=[[] for _ in range(1592)]
        for j,row in enumerate(rows):
            i=4*h+j%8//2; v=(j//8+max(E[i]))%199
            a=(v+199*((j%2-v)%2))
            for q in row:
                t,c,s=q//20,(q%20)//2,q%2
                z=t+199*((s-t)%2)
                require((z+F[i][c])%398==a)
                qc[398*(i%4)+a].append(398*c+z)
                x=(S[c]-t)%199; y=(M[i]-v)%199
                require((y-x)%199==D[i][c] and (3*y//199-3*x//199)%3 in (0,1))
                dots.add((x,y))
        require(dots=={(x,(x+d)%199) for x in range(199) for r in D[4*h:4*h+4] for d in r})
        print('CPM',side,len(dots),rows[0],len(qc))
        Path('block-H'+side+'-199.txt').write_bytes(data([sorted(row) for row in qc]))
        plot_cyclic(qc,side)
    Path('delays-199.json').write_text(json.dumps(D)+'\n')

if __name__=='__main__':
    affine('code')
    cyclic()
