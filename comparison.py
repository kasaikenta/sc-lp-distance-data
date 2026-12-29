"""Run sequentially with Python 3.10+ and a C++17 compiler from the release directory."""
import subprocess as sp,csv,statistics,os,tempfile
from pathlib import Path
with tempfile.TemporaryDirectory() as d:
 exe=Path(d)/'compare'
 sp.run([os.getenv('CXX','c++'),'-O3','-std=c++17','comparison.cpp','-o',exe],check=True)
 print('W,mode,roots,nodes,repeats_1_2_3,CPU_ms_1_2_3,median_ms',flush=True)
 for w in (8,10):
  trials=[list(csv.reader(sp.check_output([exe,str(w)],text=True).splitlines()))[1:] for j in range(3)]
  for rows in zip(*trials):
   assert all(r[:4]==rows[0][:4] for r in rows)
   print(','.join(rows[0][:4]+[' '.join(r[4]for r in rows),' '.join(r[5]for r in rows),str(statistics.median(float(r[5])for r in rows))]),flush=True)
