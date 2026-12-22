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
README.md                                                         1.1 KB
pdb1apk.ent.gz                                                   22.4 KB
```

**Where they come from:** `pdb1apk.ent.gz` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); `1CRN.pdb` (crambin, one of the smallest protein structures) and `1UBQ.pdb` (ubiquitin) from [RCSB PDB](https://www.rcsb.org/structure/).

**Reference files:** No reference/index file; format documented at [wwPDB](https://www.wwpdb.org/documentation/file-format).
