"""Regenerate the selected depth-12 support sequences without exploring their subtrees."""
import json
import tempfile
from pathlib import Path
from timing import samples,instrument,sample_input,check_output
from replay import E,invoke

def generate(tmp):
    hook='kept++;for(int a=0;a<12;a++)tag=tag*4099+chosen[a]+1;'
    patch=hook+"""
  cerr<<at12-1;
  for(int a=0;a<12;a++)cerr<<" "<<chosen[a];
  cerr<<endl;
  return false;"""
    exe=instrument(tmp,'mp',True,[(hook,patch)])
    for r in samples().values():
        out=invoke(exe,data=sample_input(r,38))
        check_output(json.loads(out.stdout),r['side'])
        *rows,last=out.stderr.splitlines()
        assert list(map(int,last.split()[:3]))==[r[k] for k in ('pop','sample','tag')]
        for line in rows:
            j,*path=map(int,line.split())
            yield dict(side=r['side'],idx=r['idx'],ordinal=j,path=path)

def verify_paths(index):
    groups={k:[] for k in index}
    for line in (E/'paths.jsonl').read_text().splitlines():
        r=json.loads(line)
        groups[r['side'],r['idx']].append(r)
    for key,rows in groups.items():
        r=index[key]
        assert [x['ordinal'] for x in rows]==list(range((-r['phase'])%2304,r['pop'],2304))
        tag=0
        for x in rows:
            assert x['path'][:7]==rows[0]['path'][:7]
            assert len(set(x['path']))==len(x['path'])==12
            for q in x['path']:
                assert 0<=q<3880
                tag=(tag*4099+q+1)%(1<<64)
        assert tag==r['tag']
    assert sum(map(len,groups.values()))==243
    print('APM timing design: 48 strata, 243 ordered samples, all ordinals and tags matched.')

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as folder:
        verify_paths(samples())
        assert list(generate(Path(folder)))==[json.loads(x) for x in (E/'paths.jsonl').read_text().splitlines()]
        print('All 243 depth-12 paths reconstructed at cutoff 38.')
