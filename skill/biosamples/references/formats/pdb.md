# PDB

The Protein Data Bank format (Bernstein et al., 1972-1977; fixed-column 80-character
lines: ATOM, HETATM, CONECT, HEADER/TITLE/REMARK) is the oldest and still most widely
recognised structure format. mmCIF is replacing it for large assemblies and for the PDB
archive itself, but PyMOL, Chimera, VMD, Rosetta, MODELLER and PDBFixer all read PDB
natively. The `pdb1apk.ent.gz` file shows the alternate `.ent` extension used in the
PDB distribution.

**Files here (4):**

```text
1CRN.pdb                                                         48.3 KB
1UBQ.pdb                                                         76.7 KB
README.md                                                         5.9 KB
pdb1apk.ent.gz                                                   22.4 KB
```

**Where they come from:** `pdb1apk.ent.gz` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); `1CRN.pdb` (crambin, one of the smallest protein structures) and `1UBQ.pdb` (ubiquitin) from [RCSB PDB](https://www.rcsb.org/structure/).

**Reference files:** No reference/index file; format documented at [wwPDB](https://www.wwpdb.org/documentation/file-format).

## The format, fixed columns and records

A PDB file is a sequence of 80-character records. Columns 1-6 hold the record
name, and each record type has its own fixed-column layout. This is the first
atom record of `1CRN.pdb` (the N atom of THR A 1), with the column map that
ATOM and HETATM records use:

```text
ATOM      1  N   THR A   1      17.047  14.099   3.625  1.00 13.79           N
```

| Columns | Contents | Value in the line above |
|---|---|---|
| 1-6 | record name | `ATOM` |
| 7-11 | atom serial number | `1` |
| 13-16 | atom name | `N` |
| 17 | alternate location indicator | blank |
| 18-20 | residue name | `THR` |
| 22 | chain identifier | `A` |
| 23-26 | residue sequence number | `1` |
| 27 | insertion code | blank |
| 31-38 | x coordinate (Angstrom) | `17.047` |
| 39-46 | y coordinate | `14.099` |
| 47-54 | z coordinate | `3.625` |
| 55-60 | occupancy | `1.00` |
| 61-66 | temperature factor | `13.79` |
| 77-78 | element symbol | `N` |
| 79-80 | charge | blank |

The records before the coordinates carry the entry metadata. The start of
`1CRN.pdb`:

```text
HEADER    PLANT PROTEIN                           30-APR-81   1CRN
TITLE     WATER STRUCTURE OF A HYDROPHOBIC PROTEIN AT ATOMIC RESOLUTION.
TITLE    2 PENTAGON RINGS OF WATER MOLECULES IN CRYSTALS OF CRAMBIN
COMPND    MOL_ID: 1;
COMPND   2 MOLECULE: CRAMBIN;
COMPND   3 CHAIN: A;
EXPDTA    X-RAY DIFFRACTION
```

`HEADER` gives the classification, deposition date and entry code; `TITLE` and
`COMPND` describe the molecule; `EXPDTA` gives the experiment type. The cell
and symmetry records are in the middle of the file, for example from
`1CRN.pdb`:

```text
CRYST1   40.960   18.650   22.520  90.00  90.77  90.00 P 1 21 1      2
SSBOND   1 CYS A    3    CYS A   40                          1555   1555  2.00
```

`1CRN.pdb` has 327 ATOM records for chain A, residues 1-46, and no HETATM
records. `1UBQ.pdb` has 602 ATOM records for residues 1-76 and 58 HETATM water
records for residues 77-134, all chain A:

```text
ATOM    602  OXT GLY A  76      40.862  39.575  36.251  0.25 36.27           O
TER     603      GLY A  76
HETATM  604  O   HOH A  77      45.747  30.081  19.708  1.00 12.43           O
```

`pdb1apk.ent.gz` is gzip-compressed and has 941 ATOM records (residues
143-401, chain A) plus 44 HETATM records. Its header says `1APK`, and `EXPDTA`
says `THEORETICAL MODEL`.

The file ends with connectivity and bookkeeping records. From `1CRN.pdb`,
which has three disulfide bonds (`SSBOND` lines) and six `CONECT` records that
pair their SG atoms:

```text
CONECT   20  282
CONECT   26  229
CONECT  116  188
CONECT  188  116
CONECT  229   26
CONECT  282   20
MASTER      225    0    0    2    2    0    0    6  327    1    6    4
END
```

`TER` closes a chain's ATOM records, `CONECT` lists bonded atom serial numbers,
`MASTER` records counts of several record types, and `END` closes the file.
`1UBQ.pdb` has no `CONECT` records.

### Things a reader must cope with

- **Columns, not spaces.** The ATOM/HETATM lines in all three files are 80
  characters long. Splitting on whitespace loses the fixed fields, and the
  atom-name and residue-name columns can appear to run together.
- **Alternate locations.** In `pdb1apk.ent.gz`, residue CMP 401 is present
  twice, once with altloc `A` and once with altloc `B` (22 atoms each). The
  altloc letter sits in column 17 directly before the residue name in columns
  18-20, so
  the line reads `ACMP` / `BCMP` unless the columns are sliced separately. The
  two copies have occupancy 1.00, and all 44 HETATM rows belong to this one
  residue. Those HETATM records also have a blank chain column, while the ATOM
  records use chain A.
- **Residue numbering is not a global index.** `1UBQ.pdb` numbers waters 77-134
  on chain A right after protein residues 1-76, separated by a `TER` record.
  `pdb1apk.ent.gz` starts at residue 143, not 1.
- **Compression and extension.** `pdb1apk.ent.gz` must be decompressed before
  parsing (`gzip -dc pdb1apk.ent.gz`), and its `.ent.gz` name does not match the
  `1APK` identifier inside its `HEADER`.
- **Models.** None of the three files has `MODEL` or `ENDMDL` records, so each
  contains a single coordinate set. Other PDB entries can contain several
  models, and a parser must follow the model number rather than assuming one.

## Sources

- [wwPDB, PDB Format](https://www.wwpdb.org/documentation/file-format): the
  record layout and the fixed-column format.
- [wwPDB, PDB Format v3.3](https://www.wwpdb.org/documentation/file-format-content/format33/v3.3.html):
  the record descriptions, including the
  [ATOM/HETATM records](https://www.wwpdb.org/documentation/file-format-content/format33/sect9.html)
  and their column numbers.
- [RCSB PDB, 1CRN](https://www.rcsb.org/structure/1CRN) and
  [RCSB PDB, 1UBQ](https://www.rcsb.org/structure/1UBQ): entry pages for the
  two sample structures.
