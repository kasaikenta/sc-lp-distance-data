# Check matrices for the two experiments

Each text line is the sorted zero-based support of one binary check row. Column numbers are physical qubit indices unless the name begins with block-. Use H_X and H_Z from the same ordering. Each display in the paper contains both sectors. Φ_X and Φ_Z are Boolean phase maps. Each dot represents a nonempty submatrix of H_X or H_Z. Only the full matrices retain the individual connections. Figures 1 and 3 are full matrices. Figures 2 and 4 are phase maps.

| Code | Physical matrices | Rows by columns | Phase view (generated) | Permutation view (generated) |
| --- | --- | --- | --- | --- |
| (4,10) CPM | HX-199.txt and HZ-199.txt | 1592 by 3980 | matrices-3980.pdf | cyclic-X.pdf and cyclic-Z.pdf |
| (3,8) APM | code-HX.txt and code-HZ.txt | 1455 by 3880 | matrices-3880.pdf | affine-X.pdf and affine-Z.pdf |

The affine files use column 485c+u and the maps in code.json. The cyclic files use column 20t+2c+s. For the cyclic permutation view use block-HX-199.txt and block-HZ-199.txt. Column 398c+z has z congruent to t modulo 199 and to s modulo 2. The check rows use the same residue convention. The shifts are in labels.json and code.cpm. Both orderings describe the same code.

Start with the 8 by 10 shift table F in code.cpm (modulo 398) or the two 6 by 8 arrays a and b in code.json (modulo 485). The first half of the rows specify X, the second half Z. The phase order uses u for the cyclic code and R and C for the affine code, as listed in from_compact.py. Each Phi-X-3980.csv, Phi-Z-3980.csv, Phi-X-3880.csv and Phi-Z-3880.csv is a binary matrix without a header. Rows index check phases and columns index qubit phases from zero. A 1 marks a nonempty block. The script compares all rows and maps. Use --write to regenerate the CSV files.

Run the following in this directory with Python 3.10 or newer. Only the standard library is needed.

    python3 -B from_compact.py
    python3 -B reproduce.py > local-checks.txt
    diff -u checks.txt local-checks.txt

The script reconstructs the two matrix pairs, checks degrees, ranks, commutation, phase counts and logical witnesses and writes the vector block plots. The cyclic checks include the X/Z permutation. The short witnesses in upper48.json and pair.json give upper bounds. The scripts do not replay the exhaustive lower-bound searches.

To generate the phase plots from the included Typst sources, use Typst 0.15 with Fira Sans installed after running reproduce.py.

    typst compile matrices-3880.typ
    typst compile matrices-3980.typ
