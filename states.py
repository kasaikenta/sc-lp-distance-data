"""Replay the state-level DP checks with instrumentation in a temporary source copy."""
import json
import tempfile
from pathlib import Path
from evidence.search import data,order,norm2,encode
from timing import samples,instrument,sample_input
from replay import read,invoke

DP=r"""
 void audit(V lb,int depthNow){
  int singles=0,impossible=0;
  V ref=0,charge[N]={},extra[N]={};
  bool seen[M]={};
  const V INF=1LL<<52;
  for(int l=0;l<nrows;l++){
   int e=rows[l];check(!seen[e]);seen[e]=true;
   int parity=0,count=0;
   for(int v:row[e]){
    count+=legal(v);
    for(int i=0;i<depthNow;i++)parity^=(chosen[i]==v);
   }
   check(parity==odd[e]);
   singles+=count==1;
   V base=0;
   for(int f=-1;f<K;f++){
    if(f>=0 && !legal(row[e][f]))continue;
    V a=0,b=INF;
    for(int i=0;i<K;i++){
     int v=row[e][i];if(!legal(v))continue;
     V cost=z[K*e+i],x=a,y=b;
     if(f==-1)charge[v]+=cost;
     a=min(i==f?INF:x,y+cost);b=min(i==f?INF:y,x+cost);
    }
    V opt=parity?b:a;
    if(f==-1){base=opt;ref+=base;}
    else if(opt>=INF/2){
     check(count==1 && parity==0);impossible++;extra[row[e][f]]+=61*D;
    }else extra[row[e][f]]+=opt-base;
   }
  }
  check(ref==lb);
  for(int v=0;v<N;v++)if(legal(v)){
   bool active=false;for(int t:adj[v])active|=seen[t];
   check(charge[v]==(active?D:0));check(extra[v]==excess(v));
  }
  cerr<<"DP "<<singles<<" "<<impossible<<endl;
 }
"""
PATCH=[(' int test(int d,',DP+' int test(int d,'),
       ('if(lb>cap){stopped++;','if(calls<=16 || (lb>cap && stopped<6))audit(lb,d);if(lb>cap){stopped++;')]

def run(tmp):
    plain=instrument(tmp,'adaptive',False,PATCH)
    sub=tmp/'sample'
    sub.mkdir()
    timed=instrument(sub,'adaptive',True,PATCH)
    index=samples()
    C,H=data()
    checks=read('checks.json')
    totals=[0,0,0]
    for h,w,case,expected in checks['records']:
        if isinstance(case,dict):
            # The two full-unit controls contain no DP observations.
            assert expected==[0,0,0]
            continue
        if isinstance(case,int):
            r=index[h,case]
            out=invoke(timed,data=sample_input(r,w))
            assert list(map(int,out.stderr.splitlines()[-1].split()[:3]))==[r[k] for k in ('pop','sample','tag')]
            status,trace='partition_complete',[]
        else:
            trace=norm2(C,read('upper48.json')[h]) if w==48 else []
            out=invoke(plain,data=encode(H,order(C,h),97,w,h,5,0,1,5,trace))
            status=case
        z=json.loads(out.stdout)
        assert z['status']==status and sorted(z['support'])==sorted(trace)
        lines=out.stderr.splitlines()[:-1]
        assert all(line.startswith(b'DP ') for line in lines)
        counts=[len(lines)]+[sum(int(line.split()[j]) for line in lines) for j in (1,2)]
        assert counts==expected,(case,counts,expected)
        totals=[x+y for x,y in zip(totals,counts)]
    assert totals==checks['totals']==[167,104,104]
    print('States, singleton rows, infeasible forced ones:',totals)

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder))
