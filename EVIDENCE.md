# Evidence for Quantum LDPC Code Constructions with Locality on a Ring

For the direct upper-bound tests in Appendix F, run `python3 -B check_inputs.py`. The [script](check_inputs.py) regenerates the rows from Examples 2 and 8 before comparing them with the search inputs. Each support must have zero syndrome against the opposite checks and must raise the rank of the same-sector checks by one. For the lower bounds, run `python3 -B verify.py` and inspect the coverage checks below.

All indices start at zero. The quick check in [verify.py](verify.py) uses exact integer arithmetic for the combinatorial tests, binary elimination for ranks and rational arithmetic for the linear programming example. Recorded timing comparisons use floating point arithmetic. [MATRICES.md](MATRICES.md) specifies the two coordinate orders. Never mix rows or support indices from different orders.

[APM distance 40](#apm-cutoff-38-and-the-tsubame-hit) · [CPM cutoff 44](#cpm-cutoff-44) · [Timing](#timing) · [Optional checks](#optional-checks)

## CPM cutoff 44

Appendices B.5.1 and F.1 establish Result 1. The empty-cut case is checked in a longer window. The complementary case crosses every cut of the original ring. Either search would report a nonempty closure even if it were a stabilizer. The records cover the Z search with X checks. The verified sector exchange transfers the result to X.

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

For example, in [plan.json](evidence/plan.json), group 43 owns 784,276 paths at depth seven as counted in [frontier.json](evidence/frontier.json). Unit 67,444 takes indices congruent to 16,597 modulo 21,394 in this group. Its 9,873,787 depth-14 paths are split again. Child 0 takes indices 0, 4800, 9600 and so on, giving 2,058 paths. In [child.json.gz](evidence/child.json.gz) the first vector starts with `[0, 4800, 3434848, 9873787, 2058]`. [check_evidence.py](check_evidence.py) repeats that count for every child and checks the aggregate.

The archived sources are [window.cpp](evidence/window.cpp), [dfs.cpp](evidence/dfs.cpp) and [resplit.cpp](evidence/resplit.cpp). The latter two read the period-199 rows and coeff.txt from the repository root. The arguments for a ring unit are the group, 120, residue, modulus and 44. A replacement adds the child index and 4800. The window program reads nine integers followed by coeff.txt on standard input. For a row (c,s,m,j,l) of units.json.gz the nine entries are 44, 0, c, c+1, s, m, visit limit, j, l. A halted unit is incomplete. The halt flag is not a witness field. The CPM drivers fail on a nonempty closure before emitting a successful completion. The normalized rows record counts. Interpreting them as exclusions depends on that program behavior and the historical completion report.

The ring check emits seven little-endian unsigned 16-bit column indices per path in depth-first order. It compares the 120 SHA-256 digests and checks the replacement digest with fourteen indices per path. The window check regenerates all 278,756 depth-ten paths and counts 338,648,143 depth-fifteen descendants by group. Only group counts and visit totals can be compared for the window. The historical independent reference programs are identified by hashes in the summary. The new checks instrument the released traversal sources and do not recreate those separate programs.

## APM cutoffs 30 to 36

These historical runs precede the complete exclusion through weight 38. Both sectors use point orbit representatives. Appendix B.3.1 treats rotation-invariant logical supports separately. Files orbits-X.json and orbits-Z.json contain the recorded lists in orbit coordinates. [check_paper.py](check_paper.py) expands each representative under the rotation, checks the listed witnesses, tests translated ranks and verifies the pairing. A separate optional census can check completeness of the fixed-support lists.

| Cutoff | Depth | X / Z paths | Units per sector | Records |
| ---: | ---: | ---: | ---: | --- |
| 30 | 5 | 6,421 / 6,339 | 1,440 | [w30.jsonl.gz](evidence/w30.jsonl.gz) |
| 32 | 6 | 39,511 / 38,341 | 9,600 | [weight32.json](weight32.json) |
| 34 | 6 | 39,511 / 38,341 | 32,000 | [w34.json.gz](evidence/w34.json.gz) and [pass34.json](evidence/pass34.json) |
| 36 | 7 | 244,722 / 243,708 | 96,000 | [w36.json.gz](evidence/w36.json.gz) and [result36.json](evidence/result36.json) |

At 30, each JSON line gives a sector and residue directly. At 32, 34 and 36, each row gives unit ID, visits, owned paths, frontier count, roots, elapsed milliseconds and support. Even IDs refer to X and odd IDs to Z. For ID i the residue is 7919 times floor(i/2) modulo the number of units per sector. An empty support records no hit. The cutoff 36 gave the earlier lower bound 38. The current lower bound uses the separate cutoff 38 below. Visits include repeated prefixes.

[search.py](evidence/search.py) encodes the APM input. For the listed runs, the first line has 3880, 97, cutoff, 5, residue, number of units per sector, depth and 0. Follow it with weight32-X.txt or weight32-Z.txt. The search sources include [spatial.cpp](evidence/spatial.cpp) and [spatial_fast.cpp](evidence/spatial_fast.cpp). The two copies with a weight32 prefix keep the file names bound to the weight-32 record. [check_reader.py](check_reader.py) derives the boundaries in Python from the opposite checks and same-sector stabilizers. It compares depth-five counts and, at depths six and seven, ordered SHA-256 digests. Each decimal column index is followed by one ASCII space and each path by a newline.

## APM cutoff 38 and the TSUBAME hit

Appendices B.5.2–B.5.3 and F.2 refer to **unrestricted** supports. Theorem 4 permits one starting point per qubit orbit. A support itself need not be invariant under any nonidentity element. Theorem 8 gives the condition under which a minimum support survives branching. The repair bounds of Theorem 5 and Lemma 1 and the conditional cost of Theorem 7 prune impossible completions. For a remaining budget of r points the message test discards a branch or choice only if its applicable cost bound exceeds Dr. Equality is allowed.

### Coverage at W = 38

[evidence/w38.jsonl.gz](evidence/w38.jsonl.gz) contains one seven-field JSON array per completed unit, compressed with gzip. The fields are unit ID, visits, owned paths, frontier size, root count, elapsed milliseconds and support. Each support is empty. The rows are grouped in the order below and sorted by ID within each group. [result38.json](evidence/result38.json) gives the four batch sizes, visit totals, program and input hashes, ordered frontier digests and eight replay controls.

| Platform | Local cost updates | X units | Z units | Total |
| --- | --- | ---: | ---: | ---: |
| TSUBAME | None | 55,001 | 55,084 | 110,085 |
| Three local machines | Method 1 | 4,505 | 4,506 | 9,011 |
| TSUBAME | Method 2 | 128,294 | 128,210 | 256,504 |
| Three local machines | Method 2 | 4,200 | 4,200 | 8,400 |
| **Total** | | **192,000** | **192,000** | **384,000** |

The first two batches contributed 119,096 completed units. Method 2 covered the remaining 264,904. Only completed units from the first stage were carried forward. Jobs that paused contributed no partial unit. The ID bitmap has 384,000 bytes, initially zero. Set byte i to one on completion of unit i. The entry bitmap_sha256 in each batch hashes this cumulative bitmap. The four batches total 15,119,512,210,004 visits, including repeated prefixes. The count depends on the pruning method.

Start with ten roots per sector. At depth seven the ordered lists contain 244,722 X paths and 243,708 Z paths. Set N = 192,000. Even IDs i select X and odd IDs select Z. Assign paths with zero-based index congruent to 7919 floor(i/2) modulo N. The multiplier is coprime to N. Every path index belongs to exactly one unit in its sector. Message updates start after this split. The options of [search.py](evidence/search.py) are mode 5, depth 7, period 97 and no guiding path. The value 0 in the method field denotes no message updates. Methods 1 and 2 are the two updates in Appendix C.2. At W = 38, Method 1 uses at most 24 sweeps at depth 12. Method 2 uses at most 32 sweeps at each of depths 12–14.

[check_reader.py](check_reader.py) independently enumerates the ordered paths from the check matrices. [check_distance40.py](check_distance40.py) checks each ID, the assigned path count, completion totals, empty supports and cumulative bitmaps. The archived exclusions give both sector distances greater than 38. Since each check matrix has column weight three, every support with zero syndrome has even weight. This gives d_X, d_Z ≥ 40.

### Trace unit 30756

The even ID selects X. Its residue is (7919 × 15378) mod 192000 = 50382. At cutoff 38 it owns paths 50382 and 242382 of the 244722 depth-seven paths. Run this from the repository root to compare the two cutoffs.

~~~sh
python3 - <<'PYTHON'
import gzip, json
with gzip.open("evidence/w38.jsonl.gz", "rt") as rows:
    row = next(r for r in map(json.loads, rows) if r[0] == 30756)
print(row)
with open("witness40.json") as f:
    hit = json.load(f)
print(hit["weight"], hit["partition"], hit["residue"], len(hit["support"]))
PYTHON
~~~

The first line is `[30756, 167932646, 2, 244722, 10, 125498, []]`. The empty list means that this completed unit reported no support at cutoff 38. The second line is `40 30756 50382 40`. The run at cutoff 40 stopped when it found a support. Only the first line contributes to the weight-38 coverage count.

### A weight-40 X logical operator

[The TSUBAME record](witness40.json) contains the original seven-field hit row, its support in increasing order, the search parameters and the matrix hashes. The unit was 30,756 in X, with residue 50,382. The search found the support after 7,902,036 visits. The visit, root and path counters in this row stop at the hit. They cannot be interpreted as completed coverage at W = 40. No full exclusion or enumeration at that cutoff is claimed.

In the block order ι = 485l + z, the indicator of this support S₄₀ satisfies H_Z x = 0. The [weight-48 Z support](upper48.json) has zero X-check syndrome and intersects S₄₀ at exactly qubit 811. Every element of the row space of H_X is orthogonal to this Z operator, so x is outside that row space. Appending x increases the rank from 1,453 to 1,454. Thus d_X = d = 40 and 40 ≤ d_Z ≤ 48.

The rotation g increases l by two modulo eight and multiplies z by 216 modulo 485. Translation T increases z by five modulo 485. Of the 388 maps Tᵃgʲ, only the identity and T³⁵g² fix S₄₀. Its orbit therefore contains 194 distinct minimum X supports. This is the size of one orbit of physical supports. It does not count all minimum supports or distinct logical classes.

### Replay and provenance

Run `python3 -B replay40.py` with a C++17 compiler. The script instruments temporary copies of [spatial.cpp](evidence/spatial.cpp), [spatial_mp.cpp](evidence/spatial_mp.cpp), [spatial_adaptive.cpp](evidence/spatial_adaptive.cpp) and [spatial_bound.cpp](evidence/spatial_bound.cpp) to emit depth-seven paths in the same text encoding as the Python enumeration. It checks both ordered digests for all four programs.

The second part builds unmodified programs. It uses spatial_bound.cpp without message updates for eight weight-38 controls and checks the recorded replay visits as well as their exclusions. The control visit counts can differ from the production counts. For the weight-40 hit it uses spatial_adaptive.cpp and compares the support and deterministic counters. These commands run locally and do not submit jobs.

The release retains the scientific fields of the completed rows, including their original timings. It omits host names, scheduler identifiers, launch scripts, unfinished rows and unrelated run history. The two input matrices and the coefficient file are byte-identical to v1.1.0. The quick check and the selected replays were run with CPython 3.14.6 and Apple Clang 17 for the compiled checks. Full resource usage and a separate proof trace for each subtree are unavailable. The historical exclusions still rely on the original programs and executions.

## Timing

Table 3 uses [comparison.csv](comparison.csv). Modes 0 through 4 correspond to successive rows, from odd-check search to counting required additions in each prefix. Measurements are per-search CPU milliseconds. The median of three measurements is reported for each cell. Neither cutoff 8 nor 10 is the exhaustive cutoff 44.

Table 4 uses [validation.jsonl](evidence/validation.jsonl). Each cutoff has 48 paired rows. The two arrays mp (Method 1) and adaptive (Method 2) give visits, process CPU seconds, calls, early terminations and sweeps. The old array comes from an earlier measurement and is excluded from the ratios. Sum the second entry for each method before dividing. The ratios are 1.86, 3.80 and 5.76 at cutoffs 38, 40 and 42. The experiments do not measure the joint bound of Theorem 6 with nonzero prefix costs. None of these timings establishes a distance bound.

[Sampling records](evidence/sampling.json) retain the numerical selection fields from the original experiment. [Ordered paths](evidence/paths.jsonl) were reconstructed for this release. For each side X then Z, divide the depth-seven list of length F into 24 strata using endpoints floor(tF/24). Using Python random.Random(130554), draw an index idx uniformly within each stratum in ascending order, then draw phase uniformly from range(2304). Of pop depth-12 descendants in DFS order, select each zero-based ordinal j satisfying (j + phase) mod 2304 = 0. The two empty samples are retained. This gives 121 X and 122 Z paths. Starting at zero per stratum, update tag to (4099 tag + q + 1) mod 2^64 for each successive column q of each selected path. This rolling checksum helps detect ordering errors. The published paths also allow direct comparison.

[timing.py](timing.py) inserts the selection rule in temporary copies of [spatial_mp.cpp](evidence/spatial_mp.cpp) and [spatial_adaptive.cpp](evidence/spatial_adaptive.cpp). For the sample it times only each selected depth-12 call including its descendants, with clock() and CLOCKS_PER_SEC. Prefix traversal and sample selection are outside that interval. New measurements are sequential. Compare the four integer columns per row, the population, sample count and tag. For [six complete units](evidence/full_pairs.json), use cutoff 38, depth seven and 192,000 residues per sector with the ID mapping above. Here the fifth entry is elapsed time. Process CPU time covers the solver from entry to result formatting. Recorded CPU totals are 92.015553 and 58.572216 seconds, a ratio of 1.57. Timing values are historical observations and may change substantially.

## Optional checks

Run individual commands from the extracted root with Python 3.10+ and assertions enabled. Compiled checks require a C++17 compiler such as Clang or GCC with 128-bit integers and compiler built-ins. The wrappers compile temporary programs. Set CXX to a compiler executable if needed. The rotation-invariant census invokes c++ directly. The timing replays can each take several minutes.

~~~sh
python3 -B replay40.py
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
* The census regenerates the complete rotation-fixed lists in quotient coordinates through weight 12. The comparison mode recomputes all Table 3 root and visit counts. The independent Python comparison checks the last three modes at each cutoff.
* The quick check compares parity DP to enumeration for both parities and all rows of lengths one to four over 0, ±1, ±12288, ±61440. The messages mode checks the compiled adaptive row minima and forced-one penalties on all 5,600 cases and the single-test implementation on its 5,586 nonsingleton cases. An infeasible forced one uses the finite lower bound 61 times 12288.
* [states.py](states.py) regenerates the tests identified in [checks.json](evidence/checks.json). For each control at 20 and 48 and each indicated sampled run, check the first 16 successful workspace initializations and any bound cut among the first six such cuts. Recompute row parity, cost conservation, the objective and forced penalties after redistribution. The expected totals are 167 states, 104 singleton rows and 104 infeasible forced ones. The two full-unit controls with zero state tests are covered by the full timing replay.
* [paths.py](paths.py) regenerates the ordered sample at cutoff 38 and stops at depth 12. The last two commands rerun both algorithms and check the sample and full-unit records as described above.

## Provenance and limitations

The public snapshot retains the numerical inputs, archived program sources, physical support lists, normalized unit records and measured times. The weight-30 records were extracted from three logs, sorted by sector and shard and serialized as compressed JSON Lines. Machine headers and end markers were omitted. The two lists of fixed supports were extracted unchanged. The census wrapper now uses local imports and compares against those lists. The matrix and witness checkers read data directly without requiring manuscript sources.

The earlier summaries ring44.json, pass34.json and result36.json omit operational metadata such as job identifiers, machine names, scheduler state, launch scripts and host-specific digests. Their scientific counts and outcomes are preserved. Some hashes inside the historical records identify original runs or intermediate objects. [SHA256SUMS](SHA256SUMS) lists the exact public files other than itself. Release checks validate records and arithmetic. Trust in the original programs and their execution remains necessary for the historical exclusions.
