"""Local, sequential replays of the APM experiments. Check counters, report new CPU times."""
import argparse
import json
import random
import tempfile
from pathlib import Path
from replay import ROOT,E,build,invoke,read

def samples():
    rng=random.Random(130554)
    rows=read('sampling.json')
    assert len(rows)==48
    index={}
    for j,r in enumerate(rows):
        side='XZ'[j//24]
        size=[244722,243708][j//24]
        t=j%24
        i=rng.randrange(t*size//24,(t+1)*size//24)
        phase=rng.randrange(2304)
        assert (r['side'],r['stratum'],r['idx'],r['phase'],r['stride'])==(side,t,i,phase,2304)
        assert r['sample']==len(range((-phase)%2304,r['pop'],2304))
        index[side,i]=r
    for line in (E/'validation.jsonl').read_text().splitlines():
        v=json.loads(line)
        r=index[v['side'],v['idx']]
        assert all(r[k]==v[k] for k in ('sample','stratum'))
    return index

def instrument(folder,key,subtrees,extra=()):
    name='spatial_'+key
    patches=[('int main(){','#include <ctime>\nint main(){clock_t started=clock();')]
    if subtrees:
        patches+=[
            ('bool dfs(int d,U slots){','''int first7=0,phase=0,at12=0,kept=0;
U timednodes=0,ticks=0,tag=0;
struct Timing{
 clock_t start;U before;bool on;
 Timing(bool active):on(active){if(on){before=nodes;start=clock();}}
 ~Timing(){if(on){ticks+=clock()-start;timednodes+=nodes-before;}}
};
bool dfs(int d,U slots){'''),
            ('if(d==depth){if((fr++%parts)!=shard)return false;owned++;}',
             '''if(d==7){int ix=fr++;if(ix!=first7)return false;owned++;}
 if(d==12){
  if((at12++ + phase)%parts!=0)return false;
  kept++;for(int a=0;a<12;a++)tag=tag*4099+chosen[a]+1;
 }
 Timing timer(d==12);'''),
            ('  string extra;', '  cin>>first7>>phase;check(bool(cin));\n  string extra;')]
        fields='at12<<" "<<kept<<" "<<tag<<" "<<timednodes<<" "<<ticks'
    else:
        fields='clock()-started'
    patches.append(('  cout<<"{','  cerr<<'+fields+'<<" "<<CLOCKS_PER_SEC<<endl;\n  cout<<"{'))
    return build(folder,name,patches+list(extra))

def payload(side,w,shard,parts):
    return f'3880 97 {w} 5 {shard} {parts} 7 0\n'.encode()+(ROOT/f'weight32-{side}.txt').read_bytes()

def sample_input(r,w):
    return payload(r['side'],w,0,r['stride'])+f"{r['idx']} {r['phase']}\n".encode()

def check_output(z,side):
    assert z['status']=='partition_complete' and not z['support'] and z['roots']==10
    assert z['owned']==1 and z['frontier']=={'X':244722,'Z':243708}[side]

def run(tmp,subtrees):
    engines={k:instrument(tmp,k,subtrees) for k in ('mp','adaptive')}
    index=samples()
    if subtrees:
        records=[json.loads(x) for x in (E/'validation.jsonl').read_text().splitlines()]
    else:
        records=read('full_pairs.json')['runs']
    for w in ([38,40,42] if subtrees else [38]):
        cpu={k:0.0 for k in engines}
        count=0
        for v in records:
            if v.get('w',38)!=w:
                continue
            if subtrees:
                side=v['side']
                r=index[side,v['idx']]
                data=sample_input(r,w)
                odd=r['stratum']%2
            else:
                odd=v['id']%2
                side='XZ'[odd]
                data=payload(side,w,7919*(v['id']//2)%192000,192000)
            for k in (list(engines) if odd else reversed(engines)):
                out=invoke(engines[k],data=data)
                z=json.loads(out.stdout)
                check_output(z,side)
                *metadata,ticks,hz=map(int,out.stderr.split())
                if subtrees:
                    pop,n,tag,nodes=metadata
                    assert [pop,n,tag]==[r[q] for q in ('pop','sample','tag')]
                    assert z['mp_sweeps']==v[k][4]
                else:
                    assert not metadata
                    nodes=z['nodes']
                assert [nodes,z['mp_calls'],z['mp_cut']]==[v[k][i] for i in (0,2,3)],(v,k,z)
                cpu[k]+=ticks/hz
            count+=1
        assert count==(48 if subtrees else 6)
        print(w,count,'pairs matched. New process CPU seconds',cpu,flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('test',choices=['samples','full'])
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder),parser.parse_args().test=='samples')
