# Matching the paper to the search inputs

All indices start at zero. A line in a check file lists the column indices of the ones in that row. Each set of checks has J block rows, L block columns and block size P = pq, with p phases and q sheets. A qubit in block column l at local index z has phase v = z mod p and sheet s = z mod q.

| Paper | J, L | p, q, P | Block order | Matrix size per sector | Order of the logical supports |
| --- | --- | --- | --- | --- | --- |
| §3.1, CPM | 4, 10 | 199, 2, 398 | [X](block-HX-199.txt), [Z](block-HZ-199.txt) | 1592 × 3980 | Search order [X](HX-199.txt), [Z](HZ-199.txt) |
| §3.2, APM | 3, 8 | 97, 5, 485 | [X](code-HX.txt), [Z](code-HZ.txt) | 1455 × 3880 | Block order |

[check_inputs.py](check_inputs.py) uses separate X and Z tables. For each check type j it computes t = (v + Δ) mod p and h = (As + B) mod q using the corresponding entry of that sector. The local row y is the unique integer in [0,P) with residues t and h. The full entry is in row jP + y and column lP + z. The final byte comparison includes row order and the sorted indices on every line.

## CPM coordinates

Read Δ and B on each side from Example 2 and set A = 1. The archived [exponents](code.cpm) are the shifts with residues Δ modulo 199 and B modulo 2. [labels.json](labels.json) stores the centered phase shifts E and the sheet shifts B. In these combined files the X rows come first.

The lists named physical in [pair.json](pair.json) use **search order**. Column 398l + z becomes 20v + 2l + s. A check with phase t and sheet h becomes row 8((t − max E[j,:]) mod 199) + 2j + h in its own sector (§3.1.2). Thus qubit 811 in block order (l = 2, z = 15) becomes 305 in search order and 3945 in the common phase order. Apply the same permutation to a support and its matrix before testing its syndrome.

## APM coordinates

For each sector and row, Example 8 gives (ξ, η, a, b, α, β). Initialize (Δ,A,B) to (ξ,1,0) and (η,a,b) in columns 0 and 1. To advance two columns, multiply Δ by 22 modulo 97 and replace (A,B) by (αA, αB + β) modulo 5. Three steps from each initial column produce all eight columns. A fourth checks closure.

The [archived coefficients](code.json) combine the phase and sheet residues as in Example 9. Both [the X support](witness40.json) and [the Z support](upper48.json) use ι = 485l + z. The older label q = 485c + z in the hit record denotes this index. Columns 1032 and 644 are exactly the intersection of X row 353 with Z row 228.

## Phase maps

The [CPM X](Phi-X-3980.csv), [CPM Z](Phi-Z-3980.csv), [APM X](Phi-X-3880.csv) and [APM Z](Phi-Z-3880.csv) maps mark occupied blocks in the common phase order. The block sizes are 8 × 20 and 15 × 40, respectively. The maps omit sheet information. Use the full check matrices for syndromes and ranks.

Run `python3 -B from_compact.py` to cross-check the stored coefficients, matrices and phase maps. Run `python3 -B check_ring.py` for the pairings and the row-difference bounds in Table 1. These layout checks do not establish distance bounds. The Z search changes C[0] from 5 to 16 only for its auxiliary repair calculation. The APM matrices and common phase maps stay fixed.

To regenerate the matrix plots, run `python3 -B reproduce.py > local-checks.txt` and compare with `diff -u checks.txt local-checks.txt`. For phase plots, compile matrices-3980.typ and matrices-3880.typ with Typst 0.15 and Fira Sans.
