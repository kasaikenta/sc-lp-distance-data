"""Independent set-based check of the last three rows at both cutoffs."""
import csv,json
from pathlib import Path
if not __debug__: raise ValueError("enable assertions")
def rows(s):
 return [tuple(map(int,t.split()))for t in Path('H'+s+'-199.txt').read_text().splitlines()]
X,Z=rows('X'),rows('Z')
def transpose(R):
 a=[set() for _ in range(3980)]
 for j,row in enumerate(R):
  for q in row:a[q].add(j)
 assert all(len(r)==4 for r in a)
 return a
A,B=map(transpose,[X,Z])
E=json.loads(Path('labels.json').read_text())['E']
lo=[min(row[c]+h for row,h in zip(E,[0,0,-17,-27]))for c in range(10)]
x=[(q//20+lo[q%20//2])%199 for q in range(3980)]
roots=[q for q,a in enumerate(x) if a==198]
assert len(roots)==20
def count(W,mode):
 cap=[W*(v+1)//199 for v in x]
 deadline=[max(cap[q]for q in row)for row in X]
 def walk(chosen,odd,blocked):
  assert odd
  n=1
  if len(odd)>4*(W-len(chosen)):return n
  checks=sorted(odd,key=lambda r:(deadline[r],r))
  taken=set(); required=[]
  for r in checks:
   available=set(X[r])-blocked
   if not available:return n
   if taken.isdisjoint(available):
    taken.update(available);required.append(deadline[r])
  if len(required)>W-len(chosen):return n
  # Unit-time slots: sorting all maximum slots and comparing to 1,2,... is
  # equivalent to checking all nested threshold counts.
  slots=[cap[q]for q in chosen]
  if mode>=4 and any(k>c for k,c in enumerate(sorted(slots+required),1)):return n
  for q in X[checks[0]]:
   if q in blocked:continue
   if any(len(chosen.intersection(Z[r]))>=5 for r in B[q]):continue
   if mode>=3 and any(k>c for k,c in enumerate(sorted(slots+[cap[q]]),1)):continue
   blocked.add(q)
   n+=walk(chosen|{q},odd^A[q],blocked.copy())
  return n
 return sum(walk({q},A[q],set(roots[:i+1])) for i,q in enumerate(roots))
with open('comparison.csv') as fh:
 for r in csv.DictReader(fh):
  w,m=int(r['W']),int(r['mode'])
  if m<2:continue
  n=count(w,m);assert n==int(r['nodes'])
  print(w,m,n)
