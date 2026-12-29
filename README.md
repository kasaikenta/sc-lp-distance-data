# Quantum LDPC Code Constructions with Locality on a Ring

Data and verification programs for two quantum low-density parity-check codes built from circulant permutation matrices (CPMs) and affine permutation matrices (APMs). **The affine code has minimum distance 40.** Release [v1.2.0](https://github.com/kasaikenta/sc-lp-distance-data/releases/tag/v1.2.0) includes the TSUBAME result, the complete exclusion records through weight 38 and the [weight-40 X logical support](witness40.json).

| Paper | Permutation blocks | Length n | Dimension k | Maximum delay | Excluded through W | Logical weight | Unrestricted distance |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| §2.9.1, Result 1 | (4,10) circulant (CPM) | 3980 | 802 | 51 | 44 | 84 | 46 ≤ d ≤ 84 |
| §2.9.2, Result 2 | (3,8) affine (APM) | 3880 | 974 | 30 | 38 | 40 | **d = 40** |

[Machine-readable results](results.json) combine the construction parameters in Section 2 with the distances in Table 4. The maximum delays are optimal for the fixed arrays within the phase orders of §2.4. A permutation exchanges the CPM sectors, giving equal X and Z distances.

## Why the APM distance is 40

1. The TSUBAME and local searches covered [192,000 units in each sector](evidence/result38.json). No nontrivial logical support of weight at most 38 was reported.
2. Each column has weight three. Summing the syndrome bits modulo two gives the parity of the support size. A zero syndrome therefore rules out weight 39.
3. TSUBAME found an X support of weight 40 in unit 30,756. It has zero Z-check syndrome and meets the [weight-48 Z support](upper48.json) only at qubit 811. This odd intersection proves that the X operator is nontrivial.

Thus **d = d_X = 40** and **40 ≤ d_Z ≤ 48**. The minimum weight among supports fixed by the column rotation is 48 (§2.7.1). The unrestricted search uses symmetry to select the starting qubit and allows the support to break that rotation. The weight-40 search stopped after a hit. The full set of minimum supports and the exact Z distance remain undetermined.

## Reproduce the checks

[Download the tagged archive](https://github.com/kasaikenta/sc-lp-distance-data/archive/refs/tags/v1.2.0.zip) and run `python3 -B verify.py` in the extracted directory, or use Git.

~~~sh
git clone --branch v1.2.0 --depth 1 https://github.com/kasaikenta/sc-lp-distance-data.git
cd sc-lp-distance-data
git rev-parse HEAD
python3 -B verify.py
~~~

The quick check uses Python 3.10 or later with assertions enabled and only the standard library. It verifies [SHA256SUMS](SHA256SUMS), reconstructs the matrices and phase maps, recomputes the row-difference bounds, checks logical supports and reads every completed unit. It also checks the timing aggregates, 5,600 parity cases and the example in Appendix C.2. It runs in a temporary directory.

For the new result alone, use `python3 -B check_distance40.py`. To regenerate the ordered paths, rerun eight weight-38 controls and recover the weight-40 support, run `python3 -B replay40.py` with a C++17 compiler. Neither command requires cluster access.

**Evidence limit.** The lower bounds rely on the original exhaustive computations. Complete partition coverage and selected reruns do not independently verify every pruning decision. The upper bounds can be checked directly from the matrices and supports. [Evidence guide](EVIDENCE.md) · [Optional checks](EVIDENCE.md#optional-checks)

## Find the data by paper section

| Paper | Question | Files |
| --- | --- | --- |
| §§2.1–2.3, Figures 1–4, Appendix A | How do the permutation blocks give the full check matrices and phase maps? | [Matrix conventions](MATRICES.md), [CPM exponents](code.cpm), [APM coefficients](code.json), [reconstruction](from_compact.py) |
| §2.4, Table 1 | Which arrays admit three sections in a common phase order? | [CPM delays](delays-199.json), [APM delays](delays-97.json), [row-difference calculation](check_ring.py) |
| §§2.5–2.6, 2.9.1, Appendix D.1 | How are the CPM bounds obtained? | [Weight-84 pair](pair.json), [sector exchange](check_paper.py), [window and ring](EVIDENCE.md#cpm-cutoff-44) |
| §2.7.1, Proposition 1 | What happens for rotation-invariant supports? | [X orbits](evidence/orbits-X.json), [Z orbits](evidence/orbits-Z.json), [census](evidence/census.py), [translated ranks and pairing](check_paper.py) |
| §2.8, Appendices B–C | How do parity and prefix bounds interact? | [Local costs](states.py), [13-point example](check_joint.py) |
| §§2.9.2–2.9.3, Appendix D.2 | How are the unrestricted APM distance and orbit size checked? | [Unit records](evidence/w38.jsonl.gz), [TSUBAME hit](witness40.json), [coverage and algebra](check_distance40.py), [replay](replay40.py) |
| §3.1, Table 2 | How do symmetry and position affect CPM search? | [CPM measurements](comparison.csv), [independent check](comparison_check.py) |
| §3.2, Table 3 | How long do the two local cost updates take? | [243 paths](evidence/paths.jsonl), [strata](evidence/validation.jsonl), [six complete units](evidence/full_pairs.json), [timings](EVIDENCE.md#timing) |
| §3.3, Table 4 | What are the unrestricted distances? | [Results](results.json), [CPM summary](evidence/ring44.json), [APM summary](evidence/result38.json) |

## Citation and version history

Kenta Kasai, *Data for Quantum LDPC Code Constructions with Locality on a Ring*, version 1.2.0, 2026. Cite the [release](https://github.com/kasaikenta/sc-lp-distance-data/releases/tag/v1.2.0) and its commit. See [CITATION.cff](CITATION.cff).

The [earlier release v1.1.0](https://github.com/kasaikenta/sc-lp-distance-data/releases/tag/v1.1.0) contains the APM exclusion through weight 36. Its matrices, logical supports of weight 48 and timing records are unchanged. The repository address and prior tags remain stable.
