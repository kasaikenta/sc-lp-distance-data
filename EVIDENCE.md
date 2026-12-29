# Guide to the evidence

All indices start at zero. The quick check in [verify.py](verify.py) uses exact integer arithmetic for the combinatorial tests, binary elimination for ranks and rational arithmetic for the linear programming example. Only recorded CPU times and their ratios require floating point comparisons. [MATRICES.md](MATRICES.md) specifies the two coordinate orders. Never mix rows or support indices from different orders.

## CPM cutoff 44

The empty-cut case is checked in a longer window. The complementary case crosses every cut of the original ring. Either search would report a nonempty closure even if it were a stabilizer. The records cover the Z search with X checks. The verified sector exchange transfers the result to X.

[check_evidence.py](check_evidence.py) checks the following arrays under [evidence](evidence). Each file ending in .json.gz contains one gzip-compressed JSON array.

| File | Contents |
| --- | --- |
| window-frontier.txt | Root, first residue and modulus, early visits, depth-10 paths, prefix visits and depth-15 paths |
| units.json.gz | Window assignments by root and both residue/modulus pairs |
| window.json.gz | Unit ID, visits, depth-10 count, halt indicator, elapsed milliseconds, depth-15 count and prefix visits |
| frontier.json and plan.json | Group counts and the allocation of ring residues in order |
| ring.json.gz | Unit ID, visits, roots, maximum depth, elapsed milliseconds, depth-7 paths and prefix visits |
| child.json.gz | For each replacement, a vector of counts and its elapsed milliseconds. The vector specifies the child and modulus, shared visits, depth-14 paths, owned paths, parent residue, parent paths, group, group modulus, roots, visits, maximum depth and prefix visits. |
| ring44.json | Aggregate counts and selected replay comparisons |

The 278,756 window paths at depth ten yield 27,882 groups and 37,288 final units. The 377 ring roots give 44,074,291 paths at depth seven. Of the 412,206 ring units, 412,205 have direct records. Unit 67,444 was replaced by all 4,800 children. Count their shared prefix only once. The final counts are 5,682,402,914,453 window visits and 110,299,663,621,660 ring visits.

The archived sources are [window.cpp](evidence/window.cpp), [dfs.cpp](evidence/dfs.cpp) and [resplit.cpp](evidence/resplit.cpp). The latter two read the period-199 rows and coeff.txt from the repository root. The arguments for a ring unit are the group, 120, residue, modulus and 44. A replacement adds the child index and 4800. The window program reads nine integers followed by coeff.txt on standard input. For a row (c,s,m,j,l) of units.json.gz the nine entries are 44, 0, c, c+1, s, m, visit limit, j, l. A halted unit is incomplete.

## APM cutoffs 30 to 36

Point representatives are used in both sectors. Fixed supports contribute upper bounds only. Files orbits-X.json and orbits-Z.json contain the recorded lists in orbit coordinates. [check_paper.py](check_paper.py) expands each representative under the rotation, checks the listed witnesses, tests translated ranks and verifies the pairing. A separate optional census can check completeness of the fixed-support lists.

| Cutoff | Depth | X / Z paths | Units per sector | Records |
| ---: | ---: | ---: | ---: | --- |
| 30 | 5 | 6,421 / 6,339 | 1,440 | [w30.jsonl.gz](evidence/w30.jsonl.gz) |
| 32 | 6 | 39,511 / 38,341 | 9,600 | [weight32.json](weight32.json) |
| 34 | 6 | 39,511 / 38,341 | 32,000 | [w34.json.gz](evidence/w34.json.gz) and [pass34.json](evidence/pass34.json) |
| 36 | 7 | 244,722 / 243,708 | 96,000 | [w36.json.gz](evidence/w36.json.gz) and [result36.json](evidence/result36.json) |

At 30, each JSON line gives a sector and residue directly. At 32, 34 and 36, each row gives unit ID, visits, owned paths, frontier count, roots, elapsed milliseconds and support. Even IDs refer to X and odd IDs to Z. For ID i the residue is 7919 times floor(i/2) modulo the number of units per sector. An empty support records no hit. Only the final cutoff is needed for the reported lower bound. Visits include repeated prefixes.

[search.py](evidence/search.py) encodes the APM input. For the listed runs, the first line has 3880, 97, cutoff, 5, residue, number of units per sector, depth and 0. Follow it with weight32-X.txt or weight32-Z.txt. The search sources include [spatial.cpp](evidence/spatial.cpp) and [spatial_fast.cpp](evidence/spatial_fast.cpp). The two copies with a weight32 prefix keep the file names bound to the weight-32 record.

## Timing

Table 1 uses [comparison.csv](comparison.csv). Modes 0 through 4 correspond to successive rows, from odd-check search to repairs within prefixes. Measurements are per-search CPU milliseconds. The median of three measurements is reported for each cell. Neither cutoff 8 nor 10 is the exhaustive cutoff 44.

Table 2 uses [validation.jsonl](evidence/validation.jsonl). For each cutoff the 48 strata cover 121 X and 122 Z sampled subtrees. Each record gives the sector, depth-seven index, stratum, sample count and measurements. The first two entries of each method array are visits and CPU seconds. The records do not identify every depth-12 descendant. The separate [six-unit comparison](evidence/full_pairs.json) at 38 gives 92.015553 and 58.572216 CPU seconds. The sources are [spatial_mp.cpp](evidence/spatial_mp.cpp) and [spatial_adaptive.cpp](evidence/spatial_adaptive.cpp). The sample ratios and six-unit ratio are checked against [summary.json](evidence/summary.json). Timings depend on hardware and scheduling. The combined prefix-price bound was not benchmarked.

## Optional checks

The following commands are independent of the quick check. They perform local computation and can take much longer. Run them from the root with Python 3.10 or later and a C++17 compiler.

~~~sh
python3 -B weight32.py
python3 -B comparison_check.py
python3 -B evidence/census.py
~~~

The first verifies depth-six boundaries and replays six weight-32 units. The second recomputes visits for the last three CPM comparison modes. The third compiles a temporary version of quotient.cpp that lists the invariant supports. None is needed to inspect the stored data. These search replays were not run during release preparation.

## Provenance and limitations

The public snapshot retains the numerical inputs, archived program sources, physical support lists, normalized unit records and measured times. The weight-30 records were extracted from three logs, sorted by sector and shard and serialized as compressed JSON Lines. Machine headers and end markers were omitted. The two lists of fixed supports were extracted unchanged. The census wrapper now uses local imports and compares against those lists. The matrix and witness checkers read data directly without requiring manuscript sources.

The three summaries ring44.json, pass34.json and result36.json omit operational metadata such as job identifiers, machine names, scheduler state, launch scripts and host-specific digests. Their scientific counts and outcomes are preserved. Some hashes inside the historical records identify original runs or intermediate objects. [SHA256SUMS](SHA256SUMS) lists the exact public files other than itself. Release checks validate records and arithmetic. Trust in the original programs and their execution remains necessary for the historical exclusions.
