"""Check partition accounting and timing tables, without re-running the full searches."""
import json, math, hashlib, gzip
from pathlib import Path
if not __debug__: raise RuntimeError("Assertions must be enabled")
E=Path(__file__).resolve().parent/'evidence'
def read(f):return json.loads((E/f).read_bytes())
def rows(k):return json.loads(gzip.decompress((E/(k+'.json.gz')).read_bytes()))
def sha(f):return hashlib.sha256((E/f).read_bytes()).hexdigest()
for f,h in [('w30.jsonl.gz', '036886c395d01f88aeb6fa41a3af3493f2fc10531b9e34041367e3d5e7d28048'), ('pass34.json', 'b6f0f85a0bb4c96128eb771b263b569128ca45f75899da8b4604f06e66d96cf7'), ('result36.json', '10d43da93f1e1e1911a260220cff8860ca27a41ce5ebcaa6fe6e39d1cbb5a627'), ('ring44.json', '0b164f47efb2a9913e7e4473e5ba471ea8fd5e672587c8bf7c0591c7e66435d1')]:
 assert sha(f)==h,f
for w,f,P,F in [(34,'pass34.json',32000,[39511,38341]),(36,'result36.json',96000,[244722,243708])]:
 r=read(f); a=rows('w'+str(w))
 assert r['completed']==r['total']==len(a)==2*P and r['lower']==w+2 and not r['hits'] and not r['remaining']
 assert math.gcd(7919,P)==1 and [r['boundary'][s][0] for s in 'XZ']==F
 for u,(i,n,k,b,t,ms,s) in enumerate(a):
  assert u==i and n>=k==len(range(7919*(i//2)%P,b,P)) and b==F[i%2] and t==10 and ms>=0 and s==[]
 assert sum(v[1] for v in a)==r['nodes'] and sum(v[2] for v in a)==sum(F)
 print('APM',w,len(a),r['nodes'])
assert sha('spatial_fast.cpp')==r['fast_source_sha256']
R=read('ring44.json');r=R['ring']
units=rows('units');a=rows('window');G={};info={};v=0
assert R['window']['parts']==len(units)==len(a)==37288
for line in (E/'window-frontier.txt').read_text().splitlines():
 c,s,m,early,b,pre,k=map(int,line.split())
 assert m==max(1,(b+9)//10) and 0<=s<m and (c,s,m) not in G and pre>=early+len(range(s,b,m))
 assert info.setdefault(c,(early,b,m))==(early,b,m)
 G[c,s,m]=[b,pre,k,[]];v+=pre-early
assert set(info)==set(range(10)) and len(G)==sum(m for _,_,m in info.values())==27882
assert sum(b for _,b,_ in info.values())==278756
v+=sum(t for t,_,_ in info.values())
for u,(i,n,b,h,ms,k,pre) in enumerate(a):
 assert u==i and h==0 and ms>=0
 c,s,m,j,l=units[i];g=G[c,s,m]
 assert g[:3]==[b,pre,k] and 0<=j<l and n-pre>=len(range(j,k,l))
 g[3].append((j,l));v+=n-pre
for *_,L in G.values():assert sorted(L)==[(j,len(L)) for j in range(len(L))] and L
assert v==R['window']['visits']==5682402914453
print('CPM window',len(a),v)
plan=read('plan.json');B=read('frontier.json')['parts']
assert sorted(c for c,m,_ in plan)==list(range(120)) and sum(x['roots'] for x in B)==377
assert all(0<m<=B[c]['paths'] for c,m,_ in plan)
units=[(c,j,m) for c,m,_ in plan for j in range(m)]
a=iter(rows('ring'));v=0;paths=0
assert len(units)==r['completed']==r['total']==412206 and r['verified_ring']
for u,(c,j,m) in enumerate(units):
 x=B[c];count=len(range(j,x['paths'],m));paths+=count
 if u==67444:
  assert (c,j,m,x['paths'],x['prefix'],x['roots'])==(43,16597,21394,784276,114028,4)
  continue
 i,n,b,d,ms,k,pre=next(a)
 assert i==u and (b,k,pre,c)==(x['roots'],x['paths'],x['prefix'],x['part'])
 assert n-pre>=count and 7<=d<=44 and ms>=0
 v+=n-pre
assert next(a,None) is None and paths==r['paths_completed']==44074291
a=rows('child');s=r['split'];sv=0
assert len(a)==s['completed']==s['total']==4800 and s['complete'] and s['parent']==67444
for j,(z,ms) in enumerate(a):
 k=len(range(j,9873787,4800))
 assert z[:10]==[j,4800,3434848,9873787,k,16597,784276,43,120,4] and z[12]==114028
 assert z[10]>=3548876+k and 14<=z[11]<=44 and ms>=0
 sv+=z[10]-3548876
assert sv==s['suffix_visits'] and v+3434848+sv==r['suffix_visits']
assert r['suffix_visits']+sum(x['prefix'] for x in B)==R['unique_visits']
print('CPM ring',len(units),len(a),R['unique_visits'])
T=read('summary.json');pairs=read('full_pairs.json')
for f,h in T['sha'].items():assert sha(f)==h
for k,h in pairs['source'].items():assert sha('spatial_'+k+'.cpp')==h
A=[json.loads(x) for x in (E/'validation.jsonl').read_text().splitlines()]
prior=None
for w in [38,40,42,'full38']:
 a=pairs['runs'] if w=='full38' else [x for x in A if x['w']==w]
 t=T['measurements'][str(w)]
 assert t['n']==len(a)
 if w!='full38':
  keys=sorted((x['side'],x['stratum'],x['idx'],x['sample']) for x in a)
  assert prior in (None,keys) and len(set(k[:2] for k in keys))==48
  assert [sum(x['sample'] for x in a if x['side']==s) for s in 'XZ']==[121,122]
  prior=keys
 else:assert len(set(x['id'] for x in a))==6
 for k in ['mp','adaptive']:
  assert sum(x[k][0] for x in a)==t[k][0] and abs(sum(x[k][1] for x in a)-t[k][1])<1e-6
 assert abs(t['mp'][1]/t['adaptive'][1]-t['ratio'])<1e-6
 print('CPU',w,round(t['ratio'],2))

assert sha('window-frontier.txt')==R['window']['frontier']
assert read('frontier.json')['summary']=={k:sum(x[k] for x in B) for k in ('roots','paths','prefix')}
for src in ('spatial.cpp','spatial_fast.cpp'):
 assert (E/src).read_bytes()==(E.parent/('weight32-'+src)).read_bytes()
for side in 'XZ':
 f='H'+side+'.txt'
 assert sha(f)==read('pass34.json')['cfg']['hashes'][f]
assert len(A)==144 and set(x['w'] for x in A)=={38,40,42}
for w in [38,40,42,'full38']:
 data=pairs['runs'] if w=='full38' else [x for x in A if x['w']==w]
 if w!='full38':
  assert sum(x['sample']==0 for x in data)==2
  for x in data:
   size={'X':244722,'Z':243708}[x['side']]
   s=x['stratum']
   assert 0<=s<24 and size*s//24<=x['idx']<size*(s+1)//24
   assert type(x['sample'])==int and x['sample']>=0
 for k in ['mp','adaptive']:
  for x in data:
   assert len(x[k])==5 and all(0<=a<math.inf for a in x[k])
  totals=T['measurements'][str(w)][k]
  assert len(totals)==5
  for j,expected in enumerate(totals):
   assert math.isclose(math.fsum(x[k][j] for x in data),expected,rel_tol=0,abs_tol=1e-8),(w,k,j)
print('Timing: all five columns summed for both methods in each comparison.')
from timing import samples
from paths import verify_paths
verify_paths(samples())
ids=[v['id'] for v in pairs['runs']]
assert ids==[8016,7289,2602,7989,2422,5417]
assert len({(i%2,7919*(i//2)%192000) for i in ids})==6
assert sum(i%2 for i in ids)==3
for i in ids:
 assert len(range(7919*(i//2)%192000,(244722,243708)[i%2],192000))==1
for side,w,case,_ in read('checks.json')['records']:
 if isinstance(case,dict):
  i=case['id']
  paired=next(r['adaptive'] for r in pairs['runs'] if r['id']==i)
  assert w==38 and side=='XZ'[i%2] and case['calls']==paired[2]
  assert case['receipt'][:5]==[i,paired[0],1,(244722,243708)[i%2],10] and case['receipt'][-1]==[]
