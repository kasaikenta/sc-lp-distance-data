# Spatial coupling for minimum distance verification of quantum LDPC codes

Research data and verification programs for *Spatial Coupling for Minimum Distance Verification of Quantum LDPC Codes*. Release **v1.1.0** covers the two examples below. The intervals give bounds on the unrestricted minimum distance.

| Paper | Construction | Length | Dimension | Excluded through | Logical weight | Distance |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| §3.1, Result 1 | (4,10) circulant permutation matrices (CPM) | 3980 | 802 | 44 | 84 | 46 ≤ d ≤ 84 |
| §3.2, Result 2 | (3,8) affine permutation matrices (APM) | 3880 | 974 | 36 | 48 | 38 ≤ d ≤ 48 |

Each sector has a row class partitioning the columns, so every zero-syndrome support has even weight. This gives the next even lower bound from each recorded exclusion. A physical permutation exchanges the CPM sectors. The APM exclusions cover both sectors.

## Get the data and verify the release

[Download the tagged source archive](https://github.com/kasaikenta/sc-lp-distance-data/archive/refs/tags/v1.1.0.zip) and run the following in the extracted directory. The quick check requires Python 3.10 or later with assertions enabled and uses only the standard library.

~~~sh
python3 -B verify.py
~~~

Alternatively, obtain the same revision with Git.

~~~sh
git clone --branch v1.1.0 --depth 1 https://github.com/kasaikenta/sc-lp-distance-data.git
cd sc-lp-distance-data
git rev-parse HEAD
python3 -B verify.py
~~~

The checker validates [SHA256SUMS](SHA256SUMS), copies the release files into a temporary directory, reconstructs the matrices and checks ranks, orthogonality, symmetries, logical witnesses, partition accounting and timing aggregates. It also tests the 13-point example, reconstructs the APM frontiers at depths 5 to 7, checks 5,600 row cases and verifies the timing sample indices and tags. Expect the last line to report that all checks passed and that no full distance search was rerun. No compiler, accelerator or cluster access is required. The release was checked with CPython 3.14.6.

**Scope of verification.** The lower bounds depend on the correctness and completion of historical exhaustive searches. The public records allow readers to check how the work was partitioned and what each unit reported. They do not contain a proof trace for every pruned branch. The timing comparisons are separate experiments. They do not establish a higher distance bound.

## What can I reproduce?

| Question | Check after running verify.py | Limit |
| --- | --- | --- |
| Can I verify the upper bounds? | The quick check reconstructs both pairs of check matrices and tests the witnesses. Run `python3 -B evidence/census.py` for the full fixed-support census. | The census concerns rotation-invariant supports only. |
| Do the recorded partitions cover the search? | Run `python3 -B replay.py ring` and `python3 -B replay.py window` to regenerate CPM frontier digests and counts. APM reconstruction is in the quick check. | Agreement at a frontier says nothing about the correctness of every decision below it. |
| Can I repeat exclusions? | Run `python3 -B replay.py units` and `python3 -B weight32.py` for 11 CPM and 14 APM units. | The other units were checked from records. No short independent lower-bound certificate is included. |
| Can I repeat the experiments? | The [optional checks](EVIDENCE.md#optional-checks) cover all ten Table 1 visit counts, 167 state checks, the [243 paths](evidence/paths.jsonl) per cutoff in Table 2 and six complete units. | Compare deterministic counters. CPU time and speedup depend on the machine. |

## Find the data behind a claim

| Claim | Inputs and results | How to check |
| --- | --- | --- |
| §2.8.2, joint bound | [13-point residual instance](check_joint.py) | Enumerate 8192 subsets and check the primal and dual values 11/2 and integer minimum 6. |
| §3.1, Figures 1–2 | [Shift table](code.cpm), [offsets](labels.json), [X map](Phi-X-3980.csv), [Z map](Phi-Z-3980.csv) | [Matrix conventions and files](MATRICES.md), [reconstruction](from_compact.py) |
| CPM upper bound | [Weight-84 pair](pair.json) | [Cofactor construction](upper.py), [sector exchange and rank tests](check_paper.py) |
| CPM lower bound | [Window and ring summary](evidence/ring44.json) | [Partition records](EVIDENCE.md#cpm-cutoff-44) |
| §3.2, Figures 3–4 | [Affine coefficients](code.json), [X map](Phi-X-3880.csv), [Z map](Phi-Z-3880.csv) | [Matrix conventions and files](MATRICES.md), [reconstruction](from_compact.py) |
| APM upper bound and Proposition 1 | [Weight-48 pair](upper48.json), [X orbits](evidence/orbits-X.json), [Z orbits](evidence/orbits-Z.json) | [Translated ranks, pairing and gcd](check_paper.py) |
| APM lower bound | [30](evidence/w30.jsonl.gz), [32](weight32.json), [34](evidence/pass34.json), [36](evidence/result36.json) | [Cutoffs and coverage](EVIDENCE.md#apm-cutoffs-30-to-36) |
| Tables 1–2 and six complete units | [CPM comparison](comparison.csv), [APM strata](evidence/validation.jsonl), [paired units](evidence/full_pairs.json), [totals](evidence/summary.json) | [Timing interpretation](EVIDENCE.md#timing) |

See [EVIDENCE.md](EVIDENCE.md) for schemas, provenance, archived search programs and optional replay instructions. For citation use Kenta Kasai, *Data for Spatial Coupling for Minimum Distance Verification of Quantum LDPC Codes*, version 1.1.0, 2026, [GitHub release](https://github.com/kasaikenta/sc-lp-distance-data/releases/tag/v1.1.0). Include the commit returned by the command above. Machine-readable metadata are in [CITATION.cff](CITATION.cff).
