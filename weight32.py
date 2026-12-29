"""Run from the extracted folder. Use Python 3.10+ with assertions enabled and a C++17 compiler."""
import hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path
if not __debug__: raise RuntimeError("Enable Python assertions.")
def digest(data): return hashlib.sha256(data).hexdigest()
def walk(H,h,d):
 rows=H['Z' if h=='X' else 'X']
 A=[set() for _ in range(3880)]
 S=[set() for _ in A]
 for i,r in enumerate(rows):
  for q in r:A[q].add(i)
 for i,r in enumerate(H[h]):
  for q in r:S[q].add(i)
 def visit(path,odd,blocked):
  if len(path)==d:
   yield path
   return
  assert odd and len(odd)<=len(path)+2
  if any(blocked.issuperset(rows[c])for c in odd):return
  for q in rows[min(odd)]:
   if q in blocked or (len(path)>=4 and any(sum(i in S[v]for v in path)>=4 for i in S[q])):continue
   blocked.add(q)
   yield from visit(path+(q,),odd^A[q],blocked.copy())
 orbit=[q//485%2*485+q%5 for q in range(3880)]
 for q in sorted(set(orbit)):
  yield from visit((q,),A[q],{q}|{v for v,r in enumerate(orbit)if r<q})
s=json.loads(Path('weight32.json').read_text())
for f,h in s['files'].items():assert digest(Path(f).read_bytes())==h
H={}; tails={}
for h in 'XZ':
 b=Path('code-H'+h+'.txt').read_bytes()
 assert digest(b)==s['inputs']['H'+h+'.txt']
 H[h]=[list(map(int,t.split())) for t in b.splitlines()]
 tails[h]=Path('weight32-'+h+'.txt').read_bytes()
for h,o in ['XZ','ZX']:
 rows=tails[h].splitlines()
 assert [list(map(int,t.split()))for t in rows[1:2911]]==H[o]+H[h]
 raw=b''.join((' '.join(map(str,path))+' \n').encode()for path in walk(H,h,6))
 assert [raw.count(b'\n'),digest(raw)]==s['boundary'][h]
 assert s['boundary'][h][0]==(39511 if h=='X' else 38341)
assert s['w']==32 and s['lower']==34
assert s['completed']==len(s['records'])==19200
assert sum(r[1] for r in s['records'])==s['nodes']==103913201448
seen=set()
for j,(i,n,u,f,k,ms,z) in enumerate(s['records']):
 h='XZ'[i%2]; shard=(7919*(i//2))%9600
 assert j==i and (h,shard) not in seen and not z and ms>=0 and n>=u and k==10
 seen.add((h,shard))
 assert f==s['boundary'][h][0] and u==len(range(shard,f,9600))
assert len(set(s['samples']))==6 and all(0<=i<19200 for i in s['samples'])
ids=range(19200) if '--full' in sys.argv else s['samples']
with tempfile.TemporaryDirectory() as tmp:
 exe=Path(tmp)/'baseline'
 subprocess.run([os.getenv('CXX','c++'),'-std=c++17','-O3','weight32-spatial.cpp','-o',exe],check=True)
 for i in ids:
  h='XZ'[i%2]; shard=(7919*(i//2))%9600
  b=f'3880 97 32 5 {shard} 9600 6 0\n'.encode()+tails[h]
  z=json.loads(subprocess.check_output([exe],input=b))
  assert z['status']=='partition_complete' and not z['support']
  assert [z[t]for t in ('nodes','owned','frontier','roots')]==s['records'][i][1:5]
print('Both depth-six frontiers verified. All 19,200 receipts accounted for. Replayed',len(ids),'units.')
