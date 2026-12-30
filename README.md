# Distance verification for *Quantum LDPC Code Constructions with Locality on a Ring*

The paper defines both codes. Example 2 specifies the circulant blocks by four small arrays. Example 8 gives the initial columns and recurrence coefficients for the affine blocks. The matrices here record the inputs used in the distance searches. You can rebuild them from those examples before checking the results.

| Table 2 | Directly checkable upper bounds | Lower bound using the search records | Conclusion |
| --- | --- | --- | --- |
| 3,980 qubits, CPM | X and Z logical supports of weight 84 | Window and ring exclusions through 44, even weight and sector exchange | 46 ≤ d_X = d_Z ≤ 84 |
| 3,880 qubits, APM | X weight 40 and Z weight 48 | Exclusions through 38 in each sector and even weight | **d = d_X = 40**, 40 ≤ d_Z ≤ 48 |

## Follow the verification

Use Python 3.10 or later with assertions enabled. These commands use the standard library and run locally.

~~~sh
git clone --depth 1 https://github.com/kasaikenta/sc-lp-distance-data.git
cd sc-lp-distance-data
python3 -B check_inputs.py
python3 -B verify.py
~~~

1. **Rebuild the inputs and check the upper bounds.** [check_inputs.py](check_inputs.py) starts with the printed tables, applies the phase and sheet maps, and compares all six matrix files byte for byte. It uses the regenerated rows to test the syndrome and binary rank of each support. For the CPM pair the rank goes from 1,589 to 1,590. For the APM pair it goes from 1,453 to 1,454. The latter supports intersect only at qubit 811. To generate the matrices in isolation, copy just this script and run `python3 -B check_inputs.py --write rebuilt` with a new output directory.
2. **Check coverage of the lower-bound searches.** [verify.py](verify.py) checks [file hashes](SHA256SUMS), matrix reconstruction, the logical supports, and the recorded partitions. Start with [the CPM replacement unit](EVIDENCE.md#cpm-cutoff-44) or [APM unit 30756 at two cutoffs](EVIDENCE.md#trace-unit-30756). The final APM check accounts for 384,000 distinct completed units.
3. **Rerun selected searches.** With a C++17 compiler, use `python3 -B replay40.py` for the APM path lists, eight controls at weight 38 and the weight-40 hit. Use `python3 -B replay.py units` for selected CPM window and ring units and earlier APM controls. [Other replays](EVIDENCE.md#optional-checks) include generating the CPM frontiers.

**What remains dependent on the original computation?** The records show how paths were assigned and which units finished. They omit individual pruning decisions. Checking coverage or replaying selected units leaves the other exclusions dependent on the original searches. The APM search at weight 40 stopped at a hit. Its exact Z distance and the complete set of minimum supports remain open.

## Find the evidence

| Paper | What to inspect |
| --- | --- |
| §§3.1–3.2, Appendix A | [Matrix orders and correspondence with the paper](MATRICES.md). CPM supports use search order. APM supports use block order. |
| Appendix B.5.1 and F.1 | [CPM weight-84 supports](pair.json), [sector exchange](check_paper.py), [window and ring counts](evidence/ring44.json), [coverage checks](check_evidence.py) |
| Appendix B.5.2 and F.2 | [APM X support](witness40.json), [Z support](upper48.json), [completed units](evidence/w38.jsonl.gz), [summary](evidence/result38.json), [coverage checks](check_distance40.py) |
| Appendix B.3.1 | [Rotation-fixed X supports](evidence/orbits-X.json), [Z supports](evidence/orbits-Z.json), [restricted census](evidence/census.py). The restricted minimum of 48 does not bound the unrestricted minimum from below. |
| Appendix C, Tables 3 and 4 | [CPM measurements](comparison.csv), [APM paths](evidence/paths.jsonl), [timing methods](EVIDENCE.md#timing) |
| Appendices D and E | [Local cost checks](states.py), [13-point example](check_joint.py) |

## Data version

The underlying records are from [v1.2.0](https://github.com/kasaikenta/sc-lp-distance-data/releases/tag/v1.2.0), commit [00d9eec](https://github.com/kasaikenta/sc-lp-distance-data/tree/00d9eec0ffcc94812b7130d27b880c462c194601). Cite the [dataset](CITATION.cff) for those records. The current branch adds the reader guide and input check. The tagged release preserves its original instructions. In the archived [results](results.json), section labels 2.9.1 and 2.9.2 correspond to Appendices B.5.1 and B.5.2 in the revised paper.
