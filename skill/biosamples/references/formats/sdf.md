# SDF

Structure-Data File (SDF, MDL/BASF, 1990s) stores one or more molecules as MOL
blocks (V2000/V3000 atom/bond tables) plus a tags/values section; the lingua franca of
cheminformatics exchange for RDKit, Open Babel, Knime and pipelines.

**Files here (3):**

```text
3o8g_uff.sdf                                                      3.4 KB
README.md                                                         5.1 KB
cantest.sdf                                                     105.9 KB
```

**Where they come from:** `3o8g_uff.sdf`, `cantest.sdf` from [openbabel test data](https://github.com/openbabel/openbabel/tree/master/test).

**Reference files:** Spec: the MDL CTfile specification (now in [BASF SDI](https://www.basf.com/) SD file format documentation).

## The format, MOL blocks and data items

An SDF file is one or more MOL blocks separated by a line containing `$$$$`.
Each MOL block starts with three header lines (molecule name, program line,
comment line), followed by a counts line, an atom block and a bond block.
Optional lines such as `M  CHG` come next, then `M  END`. After `M  END` come
data items: a `> <TAG>` line, one or more value lines, and a blank line. The
record ends with `$$$$`.

`3o8g_uff.sdf` is a single record. Its header, counts line, first two atom
lines, first two bond lines and terminator:

```text
3O8G_O8G_A_217
 OpenBabel05011918263D

 36 38  0  0  0  0  0  0  0  0999 V2000
   33.2135   71.9381   10.5125 C   0  0  0  0  0  0  0  0  0  0  0  0
   33.0106   73.2693    9.7961 C   0  0  0  0  0  0  0  0  0  0  0  0
  1  6  1  0  0  0  0
  1 23  1  0  0  0  0
M  END
$$$$
```

The counts line ends in `V2000` and starts with the atom and bond counts in
fixed columns: 36 atoms, 38 bonds. Each atom line is a fixed-width record:
columns 1-10, 11-20 and 21-30 hold x, y and z, column 32-34 holds the element
symbol (`C` here), and twelve integer fields follow (all zero in this record).
Each bond line has seven fields: first atom, second atom, bond type, then four
zero fields. This record has no data items after `M  END`.

`cantest.sdf` holds 20 records, all V2000, separated by `$$$$`. The first three
lines of each record are a name (for example `8978`), the program line
`  -OEChem-07091016032D` and a blank comment line. Its data items are
PubChem properties:

```text
> <PUBCHEM_COMPOUND_CID>
8978

> <PUBCHEM_MOLECULAR_FORMULA>
C32H16CuN8

> <PUBCHEM_OPENEYE_CAN_SMILES>
C1=CC=C2C(=C1)C3=NC4=NC(=NC5=NC(=NC6=NC(=NC2=N3)C7=CC=CC=C76)C8=CC=CC=C85)C9=CC=CC=C94.[Cu]

> <PUBCHEM_TOTAL_CHARGE>
0
```

The first record has 57 atoms, 64 bonds and 28 data items; the 20 records
carry between 27 and 33 data items each. Seven records also contain an
`M  CHG` line before `M  END`, for example record `9418`:

```text
M  CHG  2   1  -1   3   1
M  END
```

### Things a reader must cope with

- **Records, not files, are the unit.** `cantest.sdf` contains 20 molecules. A
  reader must split on `$$$$`, not on blank lines or on `M  END`, and must keep
  the data items that follow `M  END`. The file ends with a `$$$$` after the
  twentieth record.
- **Data items have their own terminator.** Each `> <TAG>` line is followed by a
  value line and then a blank line. Values can be long: the longest line in
  `cantest.sdf` is 167 characters (a `PUBCHEM_NIST_INCHI` value), and the
  `PUBCHEM_CACTVS_SUBSKEYS` value is 156 characters. Reading line-by-line and
  stopping at a blank line after `M  END` loses the properties.
- **V2000 is fixed-width.** The counts line and atom and bond blocks are not
  meant to be parsed by arbitrary whitespace splitting: x, y and z are each
  10-character fields and the element symbol occupies columns 32-34. The
  `V2000` token at the end of the counts line identifies the block version.
  All 20 records in `cantest.sdf` and the single record in `3o8g_uff.sdf` are
  V2000; there are no V3000 blocks here.
- **Charges appear in two places.** Seven records in `cantest.sdf` add `M  CHG`
  lines between the bond block and `M  END`, and the same records also have
  nonzero charge codes in the atom block (for example record `9418` has `Cl`
  with code `5` and `N` with code `3`, plus `M  CHG  2   1  -1   3   1`).
  A parser that reads only one of the two charge encodings sees an incomplete
  charge assignment.
- **The first three lines are headers.** The program line differs between the
  two files (` OpenBabel05011918263D` and `  -OEChem-07091016032D`), and the
  title line can be a number such as `8978` or `10617`; it is not part of the
  atom table.

## Sources

- [Open Babel, MDL MOL format](https://openbabel.org/docs/FileFormats/MDL_MOL_format.html):
  the MDL MOL/SDF reader and writer documentation, including read and write
  options.
- [Open Babel, Common cheminformatics formats](https://openbabel.org/docs/FileFormats/Common_cheminformatics_Formats.html):
  the format overview that lists MDL MOL/SDF among supported formats.
- [RDKit, Getting Started in Python](https://www.rdkit.org/docs/GettingStartedInPython.html):
  the `SDMolSupplier` interface used to read SDF files into RDKit.
- [Open Babel test data](https://github.com/openbabel/openbabel/tree/master/test):
  the source of `3o8g_uff.sdf` and `cantest.sdf`.
