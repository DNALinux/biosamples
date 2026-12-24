# Tripos MOL2

Tripos MOL2 (1992) is the Sybyl molecule format: `@<TRIPOS>MOLECULE/ATOM/BOND/…`
records with atom types and charges — a common interchange for ligand preparation in
docking and dynamics tools (AutoDock, Open Babel, PyMOL plugins).

**Files here (3):**

```text
5sun_protein.mol2                                               761.0 KB
README.md                                                         5.6 KB
culgi_00.mol2                                                     3.5 KB
```

**Where they come from:** `culgi_00.mol2`, `5sun_protein.mol2` from [openbabel test data](https://github.com/openbabel/openbabel/tree/master/test/files).

**Reference files:** Format reference: the Tripos/Sybyl MOL2 format description (Open Babel docs).

## The format, Tripos sections

A MOL2 file is divided into sections introduced by `@<TRIPOS>` tags. Comment
lines start with `#`. The first section is always `@<TRIPOS>MOLECULE`, which
holds the molecule name, a counts line, the molecule type and the charge type.
`culgi_00.mol2` is a small-molecule example:

```text
@<TRIPOS>MOLECULE
culgi_00
 34 36 0 0 0
SMALL
USER_CHARGES

@<TRIPOS>ATOM
      1 C          -1.2975   -0.7670    0.0108 C.3     1  UNL1        0.0000
      2 C           0.0021   -0.0041    0.0020 C.ar    1  UNL1        0.0000
      3 C           1.2038   -0.6966   -0.0132 C.ar    1  UNL1        0.0000
```

The counts line has five numbers: 34 atoms, 36 bonds, then 0 substructures,
0 features and 0 sets. `SMALL` is the molecule type and `USER_CHARGES` the
charge type. The atom line has nine fields: atom id, atom name, x, y, z, Tripos
atom type, substructure id, substructure name and charge. In `culgi_00.mol2`
the types are `C.3`, `C.ar`, `O.2`, `O.co2` and `H`, and every atom line's
charge field is `0.0000`. A later section carries the formal charge:

```text
@<TRIPOS>UNITY_ATOM_ATTR
34 1
charge -1
@<TRIPOS>BOND
     1     1     2    1
     2     1    21    1
```

`UNITY_ATOM_ATTR` sits between `ATOM` and `BOND` here and records atom 34 with
a `charge` attribute of `-1`. The bond lines have four fields: bond id, first
atom id, second atom id and bond type. Bond types in this file are `1`, `2` and
`ar`.

`5sun_protein.mol2` is a much larger biopolymer example with more sections:

```text
#	Name:			<unnamed>
#	Creating user name:	vkhoa
#	Creation time:		Thu Feb 28 14:17:53 2019

@<TRIPOS>MOLECULE
****
 6185  6248   390     1     2
BIOPOLYMER
NO_CHARGES

@<TRIPOS>DICT
BIOPOLYMER macromol
@<TRIPOS>ATOM
      1 N          10.6400  -17.9060   44.5540 N.am      1 LYS3        0.0000 BACKBONE|DICT|DIRECT
```

Its sections are `MOLECULE`, `DICT`, `ATOM`, `BOND`, `SUBSTRUCTURE`, `SET`,
`NORMAL` and `RENDERING_ATTRS`. The counts line gives 6185 atoms, 6248 bonds,
390 substructures, 1 and 2; the `SET` section contains two named sets,
`CHAIN_HEAD` and `CHAIN_TAIL`. The charge type is `NO_CHARGES` and all 6185
atom charge fields are `0.0000`.

The atom lines in the protein file have a tenth field, a status string after the
charge (values include `BACKBONE|DICT|DIRECT`, `DICT`, `DICT|ESSENTIAL` and
`BACKBONE|DICT|ESSENTIAL|DIRECT`). The bond lines likewise have a fifth status
field:

```text
@<TRIPOS>BOND
     1    2   11 1    BACKBONE|DICT
     2    2    3 1    BACKBONE|DICT
@<TRIPOS>SUBSTRUCTURE
     1 LYS3        2 RESIDUE           4 B     LYS     1 ROOT LYS B   3
```

Bond types in `5sun_protein.mol2` are `1` (5016 bonds), `2` (448), `am` (419),
`ar` (364) and `un` (1). `SUBSTRUCTURE` lines have 12 fields; here the name is
`LYS3`, the second field is its root atom number (2), the chain is `B`, and the
residue is LYS 3.

### Things a reader must cope with

- **Field counts vary.** Atom lines have 9 fields in `culgi_00.mol2` and 10 in
  `5sun_protein.mol2`, where the tenth is optional status. One atom line in
  `5sun_protein.mol2` (atom 4516, `HOE1`) has only 9 fields because it has no
  status string. Bond lines have 4 fields in `culgi_00.mol2` and 5 in
  `5sun_protein.mol2`. Split on whitespace and treat the trailing fields as
  optional rather than assuming a fixed column count.
- **The order and presence of sections differ.** `culgi_00.mol2` has
  `UNITY_ATOM_ATTR` between `ATOM` and `BOND`; `5sun_protein.mol2` has `DICT`
  before `ATOM` and `SET`, `NORMAL` and `RENDERING_ATTRS` after `SUBSTRUCTURE`.
  A parser that expects only `ATOM` followed immediately by `BOND` will miss
  these sections or fail.
- **Charges may live outside the atom line.** In `culgi_00.mol2` the atom charge
  column is `0.0000` for atom 34, while `UNITY_ATOM_ATTR` gives it `charge -1`.
  In `5sun_protein.mol2` the charge type is `NO_CHARGES` and all values are
  zero. Reading only the ninth atom field is not enough.
- **Comments and non-standard names.** Comments begin with `#` and can contain
  tabs. The molecule name in `5sun_protein.mol2` is `****`, and substructure
  names such as `LYS3` carry the residue number while the atom line's
  substructure name is repeated on every atom of that residue.
- **One rare bond type.** `5sun_protein.mol2` contains a single bond of type
  `un` (bond 4281, between atoms 4508 and 4516), alongside the common `1`, `2`,
  `am` and `ar` types.

## Sources

- [Open Babel, Sybyl MOL2 format](https://openbabel.org/docs/FileFormats/Sybyl_Mol2_format.html):
  the MOL2 reader and writer documentation and its section layout.
- [Open Babel, Common cheminformatics formats](https://openbabel.org/docs/FileFormats/Common_cheminformatics_Formats.html):
  the overview page that lists the MOL2 format among Open Babel's supported
  formats.
- [Open Babel test data](https://github.com/openbabel/openbabel/tree/master/test/files):
  the source of `culgi_00.mol2` and `5sun_protein.mol2`.
