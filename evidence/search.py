import subprocess,json,hashlib,math,os,sys,itertools
from pathlib import Path
from functools import lru_cache
if not __debug__: raise RuntimeError('Use Python without -O')
BASE=Path(__file__).resolve().parent
EXE=BASE/'work/spatial'
get=lambda path:json.loads(Path(path).read_text())
def rank(rows):
 p={}
 for r in rows:
  x=sum(1<<q for q in r)
  while x and x.bit_length() in p:x^=p[x.bit_length()]
  if x:p[x.bit_length()]=x
 return len(p)
@lru_cache(None)
def data(base=BASE):
 C=get(base/'code.json');p=C['p'];n=C['n'];m=n//8;b=m//p
 assert n==8*p*b and math.gcd(p,b)==1
 HA={}
 for side in 'XZ':
  path=base/('H'+side+'.txt')
  assert hashlib.sha256(path.read_bytes()).hexdigest()==C['hashes'][path.name]
  R=[list(map(int,line.split()))for line in path.read_text().splitlines()]
  assert len(R)==3*m
  for i,r in enumerate(R):
   h=3*int(side=='Z')+i//m
   assert sorted(q//m for q in r)==list(range(8))
   for q in r:
    c=q//m
    assert (q*C['a'][h][c]+C['b'][h][c])%m==i%m
    assert C['a'][h][c]%p==1
  HA[side]=R
 return C,HA
def order(C,side,scale=13,shifts=None,offset=0):
 p=C['p'];n=C['n'];m=n//8;b=m//p;T=8*b
 assert math.gcd(scale,p)==1
 if shifts is None:
  shifts=([5,22,30,16,25,0,3,17] if side=='X' else [16,22,30,16,25,0,3,17]) if p==97 and C.get('parameter')==10 else [0]*8
 if len(shifts)!=8: raise ValueError('Expected eight shifts')
 return [((scale*q-shifts[q//m])%p)*T+((q//m*b+q%b+offset)%T)for q in range(n)]
def normalize(ordered,p,x,W):
 n=len(ordered);B=n//p;inv={v:i for i,v in enumerate(ordered)}
 assert len(inv)==n and len(set(x))==len(x)
 # Maximal cumulative excess for the actual weight, then put the anchor in phase zero.
 s=sorted(ordered[q]for q in x)
 a=max(enumerate(s,1),key=lambda j:j[0]*n-len(x)*(j[1]+1))[1]
 y=sorted([inv[(v-a//B*B)%n]for v in s],key=lambda q:(ordered[q]-a%B)%n)
 assert ordered[y[0]]==a%B
 assert all(j*n<=W*((ordered[q]-a%B)%n)for j,q in enumerate(y))
 return y
def rotation(n,p,no_rotation=False):
 m=n//8;b=m//p
 if no_rotation or p!=97 or b!=5: return 8*b,list(range(n))
 a=next(a for a in range(m)if a%p==22 and a%b==1)
 return 10,[(q//m+2)%8*m+q*a%m for q in range(n)]
def norm2(C,t,no_rotation=False):
 n=C['n'];p=C['p'];m=n//8;b=m//p
 _,turn=rotation(n,p,no_rotation)
 return min([sorted((q//m)*m+(q+delta*b)%m for q in S)
             for S in [t,[turn[q] for q in t],[turn[turn[q]]for q in t],[turn[turn[turn[q]]]for q in t]]
             for delta in range(p)])
def encode(H,O,p,W,side,mode=5,part=0,parts=1,depth=5,trace=(),no_rotation=False):
 n=len(O);other='Z'if side=='X' else 'X'
 k,g=rotation(n,p,no_rotation)
 auto=(str(k)+' '+' '.join(map(str,g))+'\n') if mode>=2 else ''
 return (f'{n} {p} {W} {mode} {part} {parts} {depth} {len(trace)}\n'+' '.join(map(str,O))+'\n'+''.join(' '.join(map(str,r))+'\n'for r in H[other]+H[side]) +auto+' '.join(map(str,trace))+'\n').encode()
def run(side,W,mode=5,part=0,parts=1,depth=5,guide=None,base=BASE,scale=13,shifts=None,offset=0,no_rotation=False):
 C,H=data(base);O=order(C,side,scale,shifts,offset)
 t=(normalize(O,C['p'],guide,W) if mode<2 else norm2(C,guide,no_rotation)) if guide else []
 b=encode(H,O,C['p'],W,side,mode,part,parts,depth,t,no_rotation)
 z=json.loads(subprocess.check_output([str(EXE)],input=b))
 if z['support']:
  v=z['support'];other='Z'if side=='X'else 'X'
  assert len(set(v))==len(v)<=W and all(len(set(v)&set(r))%2==0 for r in H[other])
  assert rank(H[side]+[v])==rank(H[side])+1
  if t:assert set(v)<=set(t)
 elif t:raise RuntimeError('invalid guided search')
 z.update(side=side,W=W,mode=mode,shard=part,shards=parts,depth=depth,trace=bool(t),input_sha256=hashlib.sha256(b).hexdigest())
 return z
if __name__=='__main__':
 import argparse
 a=argparse.ArgumentParser()
 a.add_argument('side',choices=['X','Z']);a.add_argument('W',type=int)
 a.add_argument('--part',type=int,default=0);a.add_argument('--parts',type=int,default=1)
 a.add_argument('--depth',type=int,default=5)
 a.add_argument('--mode',type=int,choices=range(6),default=5)
 a.add_argument('--no-rotation',action='store_true')
 a.add_argument('--scale',type=int,default=13)
 a.add_argument('--shifts',type=lambda s:list(map(int,s.split(','))))
 a.add_argument('--base',type=Path,default=BASE)
 print(json.dumps(run(**vars(a.parse_args()))))
