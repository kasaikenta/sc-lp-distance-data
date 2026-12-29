# Check matrices and phase maps

Sections 2.1–2.3 use a ring with p phases, m sheets per phase and type, and permutation blocks of order M = pm. There are J check types per sector and L qubit types. In the arrays the first J rows specify X and the next J specify Z. All indices start at zero. Each line of a matrix text file is the sorted support of one binary check row.

| Paper | Blocks | p | m | M | Full check matrices in block order | Size per sector | Phase maps |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| §2.2, Figures 1–2 | (4,10) CPM | 199 | 2 | 398 | [X](block-HX-199.txt), [Z](block-HZ-199.txt) | 1592 × 3980 | [X](Phi-X-3980.csv), [Z](Phi-Z-3980.csv) |
| §2.3, Figures 3–4 | (3,8) APM | 97 | 5 | 485 | [X](code-HX.txt), [Z](code-HZ.txt) | 1455 × 3880 | [X](Phi-X-3880.csv), [Z](Phi-Z-3880.csv) |

Each headerless CSV gives a Boolean phase map Φ. Row τ is the check phase and the column is the qubit phase. A 1 marks a nonempty block in the matrix ordered by phase, type and sheet. The block size is 8 × 20 for CPM and 15 × 40 for APM. Use the full matrices for syndromes and ranks.

## CPM coordinates

[code.cpm](code.cpm) contains the exponent array F modulo 398. Column 398c + z meets row coordinate y = z + F[i,c] modulo 398. Set v = z mod 199 and s = z mod 2. In [labels.json](labels.json), E is the centered residue of F modulo 199 and B is its parity. The common phase order uses x = u[c] − v modulo 199 with offsets u in [parameters-199.json](parameters-199.json). Set r[i] to the maximum of E[i,c] + u[c] over c. Then D[i,c] = r[i] − E[i,c] − u[c].

**Use the search order for the CPM logical supports.** The physical lists in [pair.json](pair.json) refer to [HX-199.txt](HX-199.txt) and [HZ-199.txt](HZ-199.txt). The column index in those files is 20v + 2c + s. Section 2.2.2 specifies the corresponding row permutation. In phase order the column index is 20x + 2c + s.

For example, block column 811 has c = 2 and z = 15. It becomes 305 in search order and 3945 in phase order. The X entry at row 643 maps to Φ_X[1,197], and the Z entry at row 80 maps to Φ_Z[197,197].

## APM coordinates

The arrays a and b in [code.json](code.json) are the full affine coefficients of Eq. (4). For q = 485c + z, the row coordinate is y = a[i,c] z + b[i,c] modulo 485. Set v = z mod 97 and s = z mod 5. The phase shift L[i,c] is b[i,c] mod 97. The sheet permutation uses the two coefficients modulo five. With R and C in [from_compact.py](from_compact.py), the phases are t = 13v − C[c] and τ = 13y + R[i] modulo 97. The delay D[i,c] is (τ − t) mod 97. For column 1032, rows 353 and 228 give Φ_X[30,0] and Φ_Z[8,0].

Both [the weight-40 X support](witness40.json) and [the rotation-invariant pair](upper48.json) use the same block order as the APM check files. The Z search changes C[0] from 5 to 16 only for the auxiliary repair calculation. The matrices and the common phase maps stay fixed.

## Reconstruct the data

~~~sh
python3 -B from_compact.py
python3 -B check_ring.py
python3 -B reproduce.py > local-checks.txt
diff -u checks.txt local-checks.txt
~~~

The first script compares every row and both phase maps per code. Use its `--write` option to regenerate the CSV files. The second checks the column pairings, the seed recurrence in Appendix A.2 and the row-difference bound b in Table 1. It tests all invertible multipliers and all row pairs. For the comparison at p = 73 it uses the first coordinates in [Ogawa and Kasai, Figure 2](https://arxiv.org/abs/2612.42953v1). The lower bounds on maximum delay are 51, 30 and 25 for p = 199, 97 and 73, respectively. The corresponding thresholds for three sections are 66, 32 and 24.

The last script regenerates matrix files and writes the full matrix plots cyclic-X.pdf, cyclic-Z.pdf, affine-X.pdf and affine-Z.pdf. For the phase maps, use Typst 0.15 with Fira Sans installed.

~~~sh
typst compile matrices-3980.typ
typst compile matrices-3880.typ
~~~
