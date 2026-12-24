# mmCIF

mmCIF (macromolecular CIF, CIF 1.1 dictionaries from the 1990s, PDB archive default
since 2014) describes structures and metadata as key-value/tagged data blocks of the CIF
syntax; it scales to mega-Dalton complexes and is the archive format of RCSB/EMDB/PDBe.
Read by gemmi, Biopython MMCIFIO, PyMOL (2.x) and Modeller.

**Files here (2):**

```text
1UBQ.cif                                                        100.8 KB
README.md                                                         5.2 KB
```

**Where they come from:** `1UBQ.cif` from [RCSB PDB](https://www.rcsb.org/structure/) (the mmCIF counterpart of the PDB in `pdb/`).

**Reference files:** `pdb/1UBQ.pdb` is the PDB twin of this file. Spec: [PDBx/mmCIF dictionary](https://mmcif.wwpdb.org/).

## The format, data blocks, tags and loops

mmCIF uses CIF syntax. A file starts with a data block name (`data_1UBQ`), and
items are tagged `_category.item`. A scalar item is a tag and a value on one
line. A loop starts with `loop_`, lists one tag per line, then gives one row per
line; `#` ends the category or loop. Values are whitespace-separated, strings
containing spaces are single-quoted, `?` means unknown and `.` means
inapplicable. The start of `1UBQ.cif`:

```text
data_1UBQ
#
_entry.id   1UBQ
#
_audit_conform.dict_name       mmcif_pdbx.dic
_audit_conform.dict_version    5.386
_audit_conform.dict_location   http://mmcif.pdb.org/dictionaries/ascii/mmcif_pdbx.dic
#
loop_
_database_2.database_id
_database_2.database_code
_database_2.pdbx_database_accession
_database_2.pdbx_DOI
PDB   1UBQ         pdb_00001ubq 10.2210/pdb1ubq/pdb
WWPDB D_1000176905 ?            ?
#
loop_
_pdbx_audit_revision_history.ordinal
_pdbx_audit_revision_history.data_content_type
_pdbx_audit_revision_history.major_revision
_pdbx_audit_revision_history.minor_revision
_pdbx_audit_revision_history.revision_date
1 'Structure model' 1 0 1987-04-16
2 'Structure model' 1 1 2008-03-24
3 'Structure model' 1 2 2011-07-13
4 'Structure model' 1 3 2024-02-14
#
```

Scalar tags carry the entry's cell and symmetry:

```text
_cell.length_a           50.840
_cell.length_b           42.770
_cell.length_c           28.950
_symmetry.space_group_name_H-M             'P 21 21 21'
_symmetry.Int_Tables_number                19
```

The coordinates are in the `_atom_site` loop. It has 21 columns and 660 rows:
602 `ATOM` rows and 58 `HETATM` water rows. Here are the column names and two
rows (the first protein atom and the first water):

```text
loop_
_atom_site.group_PDB
_atom_site.id
_atom_site.type_symbol
_atom_site.label_atom_id
_atom_site.label_alt_id
_atom_site.label_comp_id
_atom_site.label_asym_id
_atom_site.label_entity_id
_atom_site.label_seq_id
_atom_site.pdbx_PDB_ins_code
_atom_site.Cartn_x
_atom_site.Cartn_y
_atom_site.Cartn_z
_atom_site.occupancy
_atom_site.B_iso_or_equiv
_atom_site.pdbx_formal_charge
_atom_site.auth_seq_id
_atom_site.auth_comp_id
_atom_site.auth_asym_id
_atom_site.auth_atom_id
_atom_site.pdbx_PDB_model_num
ATOM   1   N N   . MET A 1 1  ? 27.340 24.430 2.614  1.00 9.67  ? 1   MET A N   1
HETATM 603 O O   . HOH B 2 .  ? 45.747 30.081 19.708 1.00 12.43 ? 77  HOH A O   1
#
```

The same coordinates appear in `pdb/1UBQ.pdb` as the first ATOM record
(`27.340 24.430 2.614`) and the first HETATM record (`45.747 30.081 19.708`).
The protein sequence is stored as a single scalar value in `_entity_poly`:

```text
_entity_poly.type                           'polypeptide(L)'
_entity_poly.pdbx_seq_one_letter_code       MQIFVKTLTGKTITLEVEPSDTIENVKAKIQDKEGIPPDQQRLIFAGKQLEDGRTLSDYNIQKESTLHLVLRLRGG
```

### Things a reader must cope with

- **Two sets of identifiers.** `_atom_site` carries both `label_*` and `auth_*`
  fields. In this file the 602 protein rows have `label_asym_id` A,
  `label_entity_id` 1 and `label_seq_id` 1-76, matching `auth_seq_id` 1-76. The
  58 water rows have `label_asym_id` B, `label_entity_id` 2 and `label_seq_id`
  `.`, while `auth_asym_id` is A and `auth_seq_id` runs from 77 to 134. Grouping
  by `label_asym_id` therefore separates the waters into chain B; grouping by
  `auth_asym_id` puts everything on chain A, as in the PDB file.
- **`.` versus `?`.** In the water rows `label_seq_id` is `.`, meaning there is
  no sequence position for the label; `pdbx_PDB_ins_code` and
  `pdbx_formal_charge` are `?`, meaning unknown. Treating `.` as the string
  `"."` or as zero will create phantom residues or charges.
- **Quoted values and `#` lines.** Single quotes are part of the CIF quoting,
  not the value: `'Structure model'` has the value `Structure model`.
  `#` is a delimiter, not a comment in the usual sense, and can end a loop.
- **No alternate locations here.** Every `label_alt_id` is `.` and every
  `pdbx_PDB_model_num` is 1. The file is a single-model structure, so the altloc
  and model handling needed for other entries are not exercised by this sample.

## Sources

- [wwPDB, PDBx/mmCIF](https://mmcif.wwpdb.org/): the PDBx/mmCIF dictionary and
  format home.
- [wwPDB, mmCIF tutorials](https://mmcif.wwpdb.org/docs/tutorials/): examples of
  data blocks, categories and loops.
- [wwPDB, File Format](https://www.wwpdb.org/documentation/file-format): the
  archive's format documentation, including the PDBx/mmCIF format.
- [RCSB PDB, 1UBQ](https://www.rcsb.org/structure/1UBQ): the entry page for the
  structure in `1UBQ.cif`.
