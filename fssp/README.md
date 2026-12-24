# FSSP

FSSP (Families of Structurally Similar Proteins; Holm & Sander, 1993) is the DALI
all-against-all protein structure-alignment database's record format: aligned residues,
Z-scores, and pairwise RMSD per block.

**Files here (2):**

```text
1cnv.fssp                                                       896.3 KB
README.md                                                         8.0 KB
```

**Where they come from:** `1cnv.fssp` from [Biopython Tests/FSSP](https://github.com/biopython/biopython/tree/master/Tests/FSSP).

**Reference files:** Format reference: the DALI/FSSP documentation (EMBL-EBI).

## The format, blocks and alignments

An FSSP file starts with header lines, then passes through `##` sections:
`SUMMARY`, `ALIGNMENTS`, `EQUIVALENCES`, `MATRICES` and `FOOTER`. The file ends
with `//`. The header of `1cnv.fssp`:

```text
FSSP      FAMILIES OF STRUCTURALLY SIMILAR PROTEINS, VERSION 1.1 (Apr 1 1998)
CREATED   Sat May  5 21:04:12 BST 2001 for dali on jura
METHOD    Dali ver. 2.0: Holm, L., Sander, C. (1993) J.Mol.Biol. 233,123-138
DATABASE  2645 protein chains
PDBID     1cnv
HEADER    SEED PROTEIN
COMPND    concanavalin b
SOURCE    (canavalia ensiformis) jack bean
AUTHOR    M.Hennig
SEQLENGTH   283
NALIGN      214
WARNING   pairs with Z<2.0 are structurally dissimilar
```

`SEQLENGTH 283` is the length of the query chain and `NALIGN 214` is the
number of aligned structures. The `SUMMARY` section has a header and 214 rows,
one per partner, sorted by Z-score:

```text
## SUMMARY: PDB/chain identifiers and structural alignment statistics
  NR. STRID1 STRID2  Z   RMSD LALI LSEQ2 %IDE REVERS PERMUT NFRAG TOPO PROTEIN
   1: 1cnv   1cnv   53.3  0.0  283   283  100      0      0     1 S    concanavalin b
   2: 1cnv   2hvm   39.2  1.7  270   273   42      0      0    10 S    hevamine (chitinaseLYSOZYME)
```

The columns are `NR.`, `STRID1` (query), `STRID2` (partner), `Z`, `RMSD`,
`LALI`, `LSEQ2`, `%IDE`, `REVERS`, `PERMUT`, `NFRAG`, `TOPO` and `PROTEIN`.
Partner identifiers carry a chain letter when the structure has one, as in
`1d2kA` and `1e9lA`, while `1cnv` and `2hvm` have no suffix. The last row is
`214: 1cnv   1qguB   2.0  2.4   64   519    3      0      0     8 S ...`, so
the file includes the Z=2.0 boundary despite the warning that pairs with Z<2.0
are structurally dissimilar.

The `ALIGNMENTS` section is split into eight blocks. The first block starts:

```text
## ALIGNMENTS     1 -   30
SeqNo PDBNo AA STRUCTURE BP1 BP2  ACC OCC .  .  .  .  :  .  .  .  .  :  .  .  .  .  :  .  .  .  .  :  .  .  .  .  :  .  .  .  .  :
   1    1   D    >         0   0   61  21 D  .. .. .. .. .. .. .. .. .. .. .. Fs .. F  .. .. .. .. .. .. .. .. Kh .. Ig Ng .. .. ..
   6    6   E  E     -a  261   0A  50 130 Ee Ge Ge Ge Ie Re Qe Ve Ve Ae Ke Fe Ie .. Me Ne Ps Ks G  Le Es Ge Re A  A  Rs Rs I  L  Ke
```

Each block uses the same eight metadata columns (`SeqNo`, `PDBNo`, `AA`,
`STRUCTURE`, `BP1`, `BP2`, `ACC`, `OCC`) followed by fixed-width partner cells,
starting at column 43 and three characters wide. There are 283 rows in each
block, one for each query residue, and the eight block headers cover partners
`1 - 30`, `31 - 60`, `61 - 90`, `91 - 120`, `121 - 150`, `151 - 180`,
`181 - 210` and `211 - 214`. The first block therefore has 30 partner cells
and the last has 4. The header marks each partner cell with `.` and every
fifth cell (5, 10, 15, 20, 25 and 30) with `:`. In the rows, a partner cell
holds the aligned residue letter in its first character and the DSSP
secondary-structure code in its second character, in lower case where present
(`Ee `, `Ge `, `Fs `); its third character is a space, and a cell with no
aligned residue is `.. `. The footer says the `AA` column uses lower case for
Cys (for example the `a` in row 23), `STRUCTURE` is the DSSP code, `ACC` is
solvent exposure and `OCC` is the number of equivalences spanning that
position.

The `EQUIVALENCES` section lists the aligned ranges, with several rows when a
partner aligns in fragments:

```text
## EQUIVALENCES: ranges of aligned residues
  NR. STRID1 STRID2      STRID1 <=> STRID2                       STRID1 <=> STRID2
   1: 1cnv   1cnv       1 - 283 <=>    1 - 283   (ASP     1 - LEU   283 <=> ASP     1 - LEU   283)
   2: 1cnv   2hvm       5 -  12 <=>    1 -   8   (THR     5 - GLY    12 <=> GLY     1 - GLY     8)
   2: 1cnv   2hvm      13 -  43 <=>   10 -  40   (GLN    13 - ILE    43 <=> ASN    10 - GLN    40)
```

There are 4290 data rows in this section (plus its header) for 214 partners.
Partner 2 (`2hvm`) alone contributes 10 fragment rows, all marked `2:` in the
first column.

The `MATRICES` section gives a rotation and translation for each partner, three
rows per partner:

```text
## MATRICES: UX+T is the least-squares superimposition of STRID2 (X) onto STRID1
  NR. STRID1 STRID2           U(.,1)    U(.,2)    U(.,3)             T(.)
   1: 1cnv   1cnv    U(1,.)   1.000000  0.000000  0.000000            0.000000
   2: 1cnv   2hvm    U(1,.)   0.180000  0.971000 -0.158000          -34.238000
   2: 1cnv   2hvm    U(2,.)  -0.134000 -0.135000 -0.982000           97.002000
   2: 1cnv   2hvm    U(3,.)  -0.974000  0.198000  0.106000            9.508000
```

There are 642 matrix rows (214 partners times 3): `U(1,.)`, `U(2,.)` and
`U(3,.)` form the 3x3 rotation, and `T(.)` is the translation. The self entry
for `1cnv` is the identity with a zero translation.

The `FOOTER` defines the column abbreviations (`Z`, `RMSD`, `LALI`, `LSEQ2`,
`%IDE`, `REVERS`, `PERMUT`, `NFRAG`, `TOPO`, `PROTEIN`, `SeqNo`, `PDBNo`, `AA`,
`STRUCTURE`, `BP1`, `BP2`, `ACC`, `OCC`) and ends the file with `//`. It cites
Holm and Sander (1996) Science 273:595-602 and states the parameters as an
elastic similarity score with threshold 0.20 and sequential alignment.

### Things a reader must cope with

- **The `ALIGNMENTS` range is a partner range.** `## ALIGNMENTS 1 - 30` means
  partner rows 1 to 30 from the summary, not query residues 1 to 30. Every
  block still has 283 rows for query residues 1-283, so there are 8 blocks of
  283 rows rather than one block per 30 residues.
- **Partner IDs are not fixed four-character tokens.** A chain letter is
  appended when present (`1d2kA`, `1e9lA`, `1e70M`), but entries without one
  stay four characters (`1cnv`, `2hvm`). Parsing columns by a fixed width for
  `STRID2` breaks on the five-character IDs.
- **Alignment rows are fixed-width, not whitespace-delimited.** The metadata
  columns occupy columns 1-41 and the three-character partner cells start at
  column 43. The `STRUCTURE` field can contain spaces: row 2 has `G >   +` in
  columns 16-24, so splitting that row on whitespace yields 40 tokens instead
  of 38 columns. Slice by column positions, and treat a `..` partner cell as a
  gap, not as two residues.
- **Equivalences are per fragment, not per partner.** The 214 partners produce
  4290 equivalence rows, because one partner can align in several fragments
  (2hvm has 10). Grouping by the `NR.` column is required before reading ranges.
- **Matrices are three lines per partner.** The 642 matrix rows are 214 groups
  of three rotated rows; treating each line as a separate partner or reading
  only one row gives an incomplete transform.
- **The file includes the Z=2.0 boundary.** The header warning says pairs with
  Z<2.0 are dissimilar, and the last summary row has Z=2.0 (`1qguB`), so a
  filter that keeps only Z>=2.0 keeps that row.

## Sources

- [EMBL-EBI, FSSP](https://www.ebi.ac.uk/dali/fssp/): the DALI/FSSP service
  page at PDBe.
- [EMBL-EBI, FSSP entry page](https://www.ebi.ac.uk/dali/fssp/fssp.html): the
  FSSP documentation page linked from the service.
- [Holm and Sander (1993), Protein Structure Comparison by Alignment of
  Distance Matrices, J. Mol. Biol. 233:123-138](https://doi.org/10.1006/jmbi.1993.1489):
  the DALI paper cited in the file header.
- [Holm and Sander (1996), Mapping the Protein Universe, Science 273:595-602](https://doi.org/10.1126/science.273.5275.595):
  the reference cited in the file footer.
- [Biopython Tests/FSSP](https://github.com/biopython/biopython/tree/master/Tests/FSSP):
  the source of `1cnv.fssp`.
