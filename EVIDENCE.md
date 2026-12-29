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

The archived sources are [window.cpp](evidence/window.cpp), [dfs.cpp](evidence/dfs.cpp) and [resplit.cpp](evidence/resplit.cpp). The latter two read the period-199 rows and coeff.txt from the repository root. The arguments for a ring unit are the group, 120, residue, modulus and 44. A replacement adds the child index and 4800. The window program reads nine integers followed by coeff.txt on standard input. For a row (c,s,m,j,l) of units.json.gz the nine entries are 44, 0, c, c+1, s, m, visit limit, j, l. A halted unit is incomplete. The halt flag is not a witness field. The CPM drivers fail on a nonempty closure before emitting a successful completion. The normalized rows record counts. Interpreting them as exclusions depends on that program behavior and the historical completion report.

The ring check emits seven little-endian unsigned 16-bit column indices per path in depth-first order. It compares the 120 SHA-256 digests and checks the replacement digest with fourteen indices per path. The window check regenerates all 278,756 depth-ten paths and counts 338,648,143 depth-fifteen descendants by group. Only group counts and visit totals can be compared for the window. The historical independent reference programs are identified by hashes in the summary. The new checks instrument the released traversal sources and do not recreate those separate programs.

## APM cutoffs 30 to 36

Point representatives are used in both sectors. Fixed supports contribute upper bounds only. Files orbits-X.json and orbits-Z.json contain the recorded lists in orbit coordinates. [check_paper.py](check_paper.py) expands each representative under the rotation, checks the listed witnesses, tests translated ranks and verifies the pairing. A separate optional census can check completeness of the fixed-support lists.

| Cutoff | Depth | X / Z paths | Units per sector | Records |
| ---: | ---: | ---: | ---: | --- |
| 30 | 5 | 6,421 / 6,339 | 1,440 | [w30.jsonl.gz](evidence/w30.jsonl.gz) |
| 32 | 6 | 39,511 / 38,341 | 9,600 | [weight32.json](weight32.json) |
| 34 | 6 | 39,511 / 38,341 | 32,000 | [w34.json.gz](evidence/w34.json.gz) and [pass34.json](evidence/pass34.json) |
| 36 | 7 | 244,722 / 243,708 | 96,000 | [w36.json.gz](evidence/w36.json.gz) and [result36.json](evidence/result36.json) |

At 30, each JSON line gives a sector and residue directly. At 32, 34 and 36, each row gives unit ID, visits, owned paths, frontier count, roots, elapsed milliseconds and support. Even IDs refer to X and odd IDs to Z. For ID i the residue is 7919 times floor(i/2) modulo the number of units per sector. An empty support records no hit. Only the final cutoff is needed for the reported lower bound. Visits include repeated prefixes.

[search.py](evidence/search.py) encodes the APM input. For the listed runs, the first line has 3880, 97, cutoff, 5, residue, number of units per sector, depth and 0. Follow it with weight32-X.txt or weight32-Z.txt. The search sources include [spatial.cpp](evidence/spatial.cpp) and [spatial_fast.cpp](evidence/spatial_fast.cpp). The two copies with a weight32 prefix keep the file names bound to the weight-32 record. [check_reader.py](check_reader.py) derives the boundaries in Python from the opposite checks and same-sector stabilizers. It compares depth-five counts and, at depths six and seven, ordered SHA-256 digests. Each decimal column index is followed by one ASCII space and each path by a newline.

## Timing

Table 1 uses [comparison.csv](comparison.csv). Modes 0 through 4 correspond to successive rows, from odd-check search to repairs within prefixes. Measurements are per-search CPU milliseconds. The median of three measurements is reported for each cell. Neither cutoff 8 nor 10 is the exhaustive cutoff 44.

Table 2 uses [validation.jsonl](evidence/validation.jsonl). Each cutoff has 48 paired rows. The two arrays mp and adaptive give visits, process CPU seconds, calls, early terminations and sweeps. The old array comes from an earlier measurement and is excluded from the ratios. Sum the second entry for each method before dividing. The ratios are 1.86, 3.80 and 5.76 at cutoffs 38, 40 and 42. The combined prefix-price bound was not benchmarked. None of these timings establishes a distance bound.

[Sampling records](evidence/sampling.json) retain the numerical selection fields from the original experiment. [Ordered paths](evidence/paths.jsonl) were reconstructed for this release. For each side X then Z, divide the depth-seven list of length F into 24 strata using endpoints floor(tF/24). Using Python random.Random(130554), draw an index idx uniformly within each stratum in ascending order, then draw phase uniformly from range(2304). Of pop depth-12 descendants in DFS order, select each zero-based ordinal j satisfying (j + phase) mod 2304 = 0. The two empty samples are retained. This gives 121 X and 122 Z paths. Starting at zero per stratum, update tag to (4099 tag + q + 1) mod 2^64 for each successive column q of each selected path. This rolling checksum helps detect ordering errors. The published paths also allow direct comparison.

[timing.py](timing.py) inserts the selection rule in temporary copies of [spatial_mp.cpp](evidence/spatial_mp.cpp) and [spatial_adaptive.cpp](evidence/spatial_adaptive.cpp). For the sample it times only each selected depth-12 call including its descendants, with clock() and CLOCKS_PER_SEC. Prefix traversal and sample selection are outside that interval. New measurements are sequential. Compare the four integer columns per row, the population, sample count and tag. For [six complete units](evidence/full_pairs.json), use cutoff 38, depth seven and 192,000 residues per sector with the ID mapping above. Here the fifth entry is elapsed time. Process CPU time covers the solver from entry to result formatting. Recorded CPU totals are 92.015553 and 58.572216 seconds, a ratio of 1.57. Timing values are historical observations and may change substantially.

## Optional checks

Run individual commands from the extracted root with Python 3.10+ and assertions enabled. Compiled checks require a C++17 compiler such as Clang or GCC with 128-bit integers and compiler built-ins. The wrappers compile temporary programs. Set CXX to a compiler executable if needed. The timing replays can each take several minutes.

~~~sh
python3 -B replay.py ring
python3 -B replay.py window
python3 -B replay.py units
python3 -B weight32.py
python3 -B evidence/census.py
python3 -B replay.py comparison
python3 -B comparison_check.py
python3 -B replay.py messages
python3 -B states.py
python3 -B paths.py
python3 -B timing.py samples
python3 -B timing.py full
~~~

* [replay.py](replay.py) checks the CPM frontiers as described above. Its units mode repeats the eight recorded direct ring comparisons, two replacements, window unit 37283, six APM units at 34 and one per sector at 36. It checks deterministic outputs, ignoring elapsed time. The separate weight32.py checks both depth-six lists and six more units. These are selected controls, with no statistical inference about the other exclusions.
* The census regenerates the complete rotation-fixed lists in quotient coordinates through weight 12. The comparison mode recomputes all Table 1 root and visit counts. The independent Python comparison checks the last three modes at each cutoff.
* The quick check compares parity DP to enumeration for both parities and all rows of lengths one to four over 0, ±1, ±12288, ±61440. The messages mode checks the compiled adaptive row minima and forced-one penalties on all 5,600 cases and the single-test implementation on its 5,586 nonsingleton cases. An infeasible forced one uses the finite lower bound 61 times 12288.
* [states.py](states.py) regenerates the tests identified in [checks.json](evidence/checks.json). For each control at 20 and 48 and each indicated sampled run, check the first 16 successful workspace initializations and any bound cut among the first six such cuts. Recompute row parity, cost conservation, the objective and forced penalties after redistribution. The expected totals are 167 states, 104 singleton rows and 104 infeasible forced ones. The two full-unit controls with zero state tests are covered by the full timing replay.
* [paths.py](paths.py) regenerates the ordered sample at cutoff 38 and stops at depth 12. The last two commands rerun both algorithms and check the sample and full-unit records as described above.

## Provenance and limitations

The public snapshot retains the numerical inputs, archived program sources, physical support lists, normalized unit records and measured times. The weight-30 records were extracted from three logs, sorted by sector and shard and serialized as compressed JSON Lines. Machine headers and end markers were omitted. The two lists of fixed supports were extracted unchanged. The census wrapper now uses local imports and compares against those lists. The matrix and witness checkers read data directly without requiring manuscript sources.

The three summaries ring44.json, pass34.json and result36.json omit operational metadata such as job identifiers, machine names, scheduler state, launch scripts and host-specific digests. Their scientific counts and outcomes are preserved. Some hashes inside the historical records identify original runs or intermediate objects. [SHA256SUMS](SHA256SUMS) lists the exact public files other than itself. Release checks validate records and arithmetic. Trust in the original programs and their execution remains necessary for the historical exclusions.
