"""Optional replay of the fixed-support census. Requires a C++17 compiler."""
import subprocess,json
from pathlib import Path
from collections import Counter
from search import rank,rotation
D=Path(__file__).resolve().parent
def perm():return rotation(3880,97)[1]
from search import data
import tempfile
def census():
 src=(D/'quotient.cpp').read_text()
 orig='solution=S;return true;'
 assert src.count(orig)==1
 change='for(int a:S)cout<<a<<" ";cout<<endl;'
 with tempfile.TemporaryDirectory() as t:
  f=Path(t)/'count.cpp';exe=Path(t)/'count'
  f.write_text(src.replace(orig,change))
  subprocess.run(['c++','-std=c++17','-O3',str(f),'-o',str(exe)],check=True)
  for h in 'XZ':
   H=data()[1]
   yield h,count(H,h,perm(),12,exe)
def count(H,h,perm,w,exe,d=4):
 g=perm;kind=f'order{d}'
 for rows in H.values():assert {tuple(sorted(g[q]for q in r))for r in rows}==set(map(tuple,rows))
 idx={};n=0
 for q in range(8*485):
  if q in idx:continue
  v=q
  for _ in range(d):
   assert v not in idx;idx[v]=n;v=g[v]
  assert v==q;n+=1
 other='Z' if h=='X' else 'X'
 def restrict(rows):
  R=sorted({tuple(sorted(j for j,m in Counter(idx[q]for q in row).items()if m%2))for row in rows}-{()})
  return R
 r=restrict(H[other])
 # A compressed stabilizer may only be used if its full lift is in the physical row space.
 piv={}
 def reduce(x):
  while x and x.bit_length()in piv:x^=piv[x.bit_length()]
  return x
 for row in H[h]:
  x=reduce(sum(1<<q for q in row))
  if x:piv[x.bit_length()]=x
 V=[0]*n
 for q,j in idx.items():V[j]|=1<<q
 # Compute the kernel of lift followed by reduction modulo the stabilizers.
 g=[];tags={}
 for i,x in enumerate(V):
  t=1<<i
  while x and x.bit_length() in piv:
   k=x.bit_length()
   x^=piv[k];t^=tags.get(k,0)
  if x:
   k=x.bit_length();piv[k]=x;tags[k]=t
  else:g.append([j for j in range(i+1)if (t>>j)&1])
 b=f'{n} {len(r)} {len(g)} {n} {w} 0\n'+''.join(str(len(v))+' '+' '.join(map(str,v))+'\n'for v in r+g)+' '.join(map(str,range(n)))+'\n'
 *lines,end=subprocess.check_output([str(exe)],input=b.encode()).decode().splitlines()
 z=json.loads(end)
 assert z['completed_roots']==n and not z['witness']
 res=set()
 for row in lines:
  t=tuple(sorted(map(int,row.split())))
  assert len(t)==len(set(t))==12 and t not in res
  v=[q for q in range(3880) if idx[q]in t]
  assert len(v)==48 and not any(len(set(v)&set(r))%2 for r in H[other])
  assert rank(H[h]+[v])==1454
  res.add(t)
 return sorted(res)
if __name__=='__main__':
 for h,v in census():
  print(h,len(v),v[:2],flush=True)
  assert json.loads(json.dumps(v)) == sorted(json.loads((D/f'orbits-{h}.json').read_text()))
