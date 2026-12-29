"""Recompute search frontiers or selected units. Only local executables in a temporary directory."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess as sp
import tempfile

if not __debug__:
    raise RuntimeError("Enable Python assertions")
ROOT = Path(__file__).resolve().parent
E = ROOT / 'evidence'

def read(name):
    path = E / name
    return json.loads(gzip.decompress(path.read_bytes()) if name.endswith('.gz') else path.read_bytes())

def build(folder, name, patches=()):
    src = E / (name + '.cpp')
    if patches:
        code = src.read_text()
        for before, after in patches:
            assert code.count(before) == 1, (src, before)
            code = code.replace(before, after)
        src = folder / (name + '.cpp')
        src.write_text(code)
    exe = folder / Path(name).name
    sp.run([os.getenv('CXX','c++'), '-std=c++17','-O3',str(src),'-o',str(exe)],check=True)
    return exe

def invoke(exe, *args, data=b''):
    return sp.run([exe,*map(str,args)], cwd=ROOT, input=data, capture_output=True, check=True)

def ring_frontier(tmp):
    # Replace the depth-seven shard filter with the archive's byte encoding.
    exe=build(tmp,'dfs',[
        ('if(d==7 && (fr++%nshard)!=shard)return;',
         '''if(d==7){
            ++fr;
            for(int i=0;i<7;++i){cout.put(char(support[i]&255));cout.put(char(support[i]>>8));}
            return;
         }'''),
        ('cout<<shard','cerr<<shard')])
    fr=read('frontier.json')
    assert len(fr['parts'])==120
    for c,item in enumerate(fr['parts']):
        out=invoke(exe,c,120,0,1,44)
        fields=out.stderr.decode().split()
        assert item['part']==c and list(map(int,fields[:6]))==[0,item['paths'],c,120,item['roots'],item['prefix']]
        assert len(out.stdout)==14*item['paths']
        assert hashlib.sha256(out.stdout).hexdigest()==item['sha256'], c
    assert {k:sum(v[k] for v in fr['parts']) for k in ('roots','paths','prefix')}==fr['summary']
    print('Ring: 120 ordered depth-7 digests matched,',fr['summary'],flush=True)
    # -1 is the native frontier-only mode of resplit.cpp. Stream the 28-byte records.
    exe=build(tmp,'resplit')
    with sp.Popen([exe,'43','120','16597','21394','44','-1','4800'],
                  cwd=ROOT,stdout=sp.PIPE,stderr=sp.PIPE) as p:
        h=hashlib.sha256()
        size=0
        for chunk in iter(lambda:p.stdout.read(1<<20), b''):
            h.update(chunk)
            size+=len(chunk)
        stats=p.stderr.read().decode().split()
        assert p.wait()==0 and stats[-1]=='excluded', stats
    assert list(map(int,stats[:10]))==[-1,4800,3434848,9873787,0,16597,784276,43,120,4]
    assert size==28*9873787 and h.hexdigest()==read('ring44.json')['ring']['split']['frontier']
    print('Replacement: ordered depth-14 digest matched for 9873787 paths.',flush=True)

def window_frontier(tmp):
    # Accumulate the per-residue counts during one traversal per root. Stop at depth 15.
    exe=build(tmp,'window',[
        ('void dfs(int d){','long long early,mid[100000],late[100000];\nvoid dfs(int d){'),
        ('''if(d==(W==26?9:10) && frontier++%parts!=shard)return;
 if(d==15 && second++%parts2!=part2)return;''',
         '''if(d==10)++frontier;
 if(d<10) ++early;
 else {
   int r=(frontier-1)%parts;
   if(d==15){++late[r];return;}
   ++mid[r];
 }'''),
        ('cout<<nodes<<" "<<frontier<<" "<<halted<<" "<<second<<" "<<before<<" ";',
         '''if(halted)abort();
         for(int i=0;i<parts;i++)
           cout<<root<<" "<<i<<" "<<parts<<" "<<early<<" "<<frontier<<" "
               <<early+mid[i]<<" "<<late[i]<<"\\n";''')])
    rows=[tuple(map(int,line.split())) for line in (E/'window-frontier.txt').read_text().splitlines()]
    coeff=(ROOT/'coeff.txt').read_bytes()
    for c in range(10):
        expected=sorted(r for r in rows if r[0]==c)
        assert 0<len(expected)<=100000
        header=f'44 0 {c} {c+1} 0 {len(expected)} 1000000000 0 1\n'.encode()
        result=invoke(exe,data=header+coeff)
        actual=[tuple(map(int,t.split())) for t in result.stdout.splitlines() if t.strip()]
        assert actual==expected,c
    print('Window: matched all',len(rows),'depth-10 groups and',sum(x[6] for x in rows),
          'depth-15 paths by count.',flush=True)

def selected_units(tmp):
    # Input IDs come from the published comparisons, except the window example.
    ring=read('ring44.json')
    plan=read('plan.json')
    records=read('ring.json.gz')
    direct=build(tmp,'dfs')
    for i,n,b,d,ms,k,pre in ring['reference']['matched']:
        assert records[i-int(i>67444)]==[i,n,b,d,ms,k,pre] and i!=67444
        start=0
        for group,count,_ in plan:
            if i<start+count:
                break
            start+=count
        j=i-start
        assert 0<=j<count
        result=invoke(direct,group,120,j,count,44).stdout.split()
        assert result[-1]==b'excluded' and list(map(int,result[:-1]))==[j,k,group,120,b,n,d,pre],i
        print('Ring',i,n,flush=True)
    del records
    children=read('child.json.gz')
    child=build(tmp,'resplit')
    for item in ring['split_reference']['matched']:
        j=item[0]
        assert item==children[j][0]
        result=invoke(child,43,120,16597,21394,44,j,4800).stdout.split()
        assert result[-1]==b'excluded' and list(map(int,result[:-1]))==item
        print('Replacement',j,item[10],flush=True)
    window=build(tmp,'window')
    i=37283
    c,s,m,j,l=read('units.json.gz')[i]
    ident,n,b,halt,ms,k,pre=read('window.json.gz')[i]
    assert ident==i and halt==0
    header=f'44 0 {c} {c+1} {s} {m} {n+1} {j} {l}\n'.encode()
    result=invoke(window,data=header+(ROOT/'coeff.txt').read_bytes()).stdout
    assert list(map(int,result.split()))==[n,b,0,k,pre]
    print('Window',i,n,flush=True)

    # Weight 34 and 36 have different boundary depths and partition counts.
    fast=build(tmp,'spatial_fast')
    for w,depth,parts,samples in [(34,6,32000,read('pass34.json')['replays']),
                                  (36,7,96000,read('result36.json')['replayed'])]:
        receipts=read(f'w{w}.json.gz')
        for ref in samples:
            i,n,owned,paths,roots,ms,support=ref
            assert ref==receipts[i] and not support
            side='XZ'[i%2]
            shard=7919*(i//2)%parts
            header=f'3880 97 {w} 5 {shard} {parts} {depth} 0\n'.encode()
            z=json.loads(invoke(fast,data=header+(ROOT/f'weight32-{side}.txt').read_bytes()).stdout)
            assert z['status']=='partition_complete' and not z['support']
            assert [z[k] for k in ('nodes','owned','frontier','roots')]==[n,owned,paths,roots],i
            print('APM',w,side,i,n,flush=True)
    print('Checked selected unit outputs only. Elapsed times were ignored.')


def comparison(tmp):
    import csv
    exe=build(tmp,'../comparison')
    with (ROOT/'comparison.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    for w in [8,10]:
        output=invoke(exe,w).stdout.decode().splitlines()
        keys=['W','mode','roots','nodes']
        actual=[[x[key] for key in keys] for x in csv.DictReader(output)]
        expected=[[x[key] for key in keys] for x in rows if int(x['W'])==w]
        assert len(actual)==5 and actual==expected
        print('CPM',w,'all five modes matched for roots and visits.',flush=True)

def messages(tmp):
    from check_reader import row_cases,D
    for name in ['spatial_mp','spatial_adaptive']:
        adaptive=name=='spatial_adaptive'
        # The single-test driver rejects workspaces containing singleton rows.
        cases=[c for c in row_cases() if adaptive or len(c[0])>=2]
        harness=r"""
int main(){
    auto &w=mp::engine;
    w.nrows=1;
    w.rows[0]=0;
    int n,p;
    while(cin>>n>>p){
        odd[0]=p;
        fill_n(w.z,mp::K,w.large);
        for(int j=0;j<n;++j)cin>>w.z[j];
        cout<<w.value();
        for(int j=0;j<n;++j)cout<<" "<<max(0,w.z[j]+w.message(ARGS));
        cout<<"\n";
    }
}
""".replace('ARGS','j,true' if adaptive else 'j')
        source=(E/(name+'.cpp')).read_text()
        exe=build(tmp,name,[(source,source[:source.index('int main(){')]+harness)])
        data=''.join(' '.join(map(str,[len(z),p,*z]))+'\n' for z,p,_,_ in cases)
        out=invoke(exe,data=data.encode()).stdout.splitlines()
        assert len(out)==len(cases)
        for line,(z,p,best,excess) in zip(out,cases):
            expected=[best,*[61*D if cost==float('inf') else cost for cost in excess]]
            assert list(map(int,line.split()))==expected,(z,p,line,expected)
        print(name,len(cases),'row minima and all forced penalties matched.',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('test',choices=['ring','window','units','comparison','messages'])
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        {'ring':ring_frontier,'window':window_frontier,'units':selected_units,'comparison':comparison,'messages':messages}[args.test](Path(folder))
