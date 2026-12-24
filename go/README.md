# Gene Ontology associations

GAF is the Gene Ontology consortium's Gene Association Format (2001): two header
lines and 17 tab-separated fields per assertion (DB, gene, GO ID, evidence code…). GPI
stores protein complex/collection metadata. These files map yeast/human gene products to
GO terms and are consumed by AmiGO, owltools, goatools, GOStats and virtually all GO-based
enrichment tools.

**Files here (4):**

```text
README.md                                                         5.7 KB
gene_association.goa_yeast.1.gaf                                 49.9 KB
goa_human_sample.gpi                                              2.6 KB
goa_yeast.gaf                                                    99.2 KB
```

**Where they come from:** `goa_yeast.gaf`, `gene_association…gaf`, `goa_human_sample.gpi` from [Biopython Tests/UniProt](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file. Format: the [GO annotation file guide](https://geneontology.org/docs/go-annotation-file-gaf-syntax/).

## The format, GAF and GPI fields

GAF is a tab-separated annotation table with `!` comment lines at the top. Every data
row has the same 17 fields, with no column-name line; the column names come from the
format specification. `goa_yeast.gaf` declares `!gaf-version: 2.1`, has 12 header lines
and 587 data rows. `gene_association.goa_yeast.1.gaf` declares version 2.0 and has 3
header lines and exactly 300 data rows, as its header says it was trimmed for Biopython
testing.

The first rows of `goa_yeast.gaf`:

```text
!gaf-version: 2.1
!Generated: 2016-10-03 09:46
!GO-version: http://purl.obolibrary.org/obo/go/releases/2016-10-01/go.owl
UniProtKB	A0A023PXA5	YAL019W-A		GO:0003674	GO_REF:0000015	ND		F	Putative uncharacterized protein YAL019W-A	YA19A_YEAST|YAL019W-A	protein	taxon:559292	20030730	SGD		
```

The fields of this row, in order:

| # | GAF field | Value in the row above |
|---|---|---|
| 1 | DB | `UniProtKB` |
| 2 | DB Object ID | `A0A023PXA5` |
| 3 | DB Object Symbol | `YAL019W-A` |
| 4 | Qualifier | empty |
| 5 | GO ID | `GO:0003674` |
| 6 | DB:Reference | `GO_REF:0000015` |
| 7 | Evidence Code | `ND` |
| 8 | With (or) From | empty |
| 9 | Aspect | `F` |
| 10 | DB Object Name | `Putative uncharacterized protein YAL019W-A` |
| 11 | DB Object Synonym | `YA19A_YEAST|YAL019W-A` |
| 12 | DB Object Type | `protein` |
| 13 | Taxon | `taxon:559292` |
| 14 | Date | `20030730` |
| 15 | Assigned By | `SGD` |
| 16 | Annotation Extension | empty |
| 17 | Gene Product Form ID | empty |

All 587 rows in `goa_yeast.gaf` have 17 fields. The 300 rows in
`gene_association.goa_yeast.1.gaf` use GAF 2.0, whose column 4 is still `Qualifier`;
rows there include `contributes_to` in column 4 and evidence codes such as `TAS` and
`IGI`. Across `goa_yeast.gaf`, the aspect counts are 211 `C`, 195 `P` and 181 `F`, and
the most frequent evidence codes are `ND` (370), `IEA` (116) and `IMP` (32). The
`With/From` column holds values such as `SGD:S000004180` when an evidence code needs
them, and synonyms in column 11 are pipe-separated.

GPI is a separate, also tab-separated, 10-field table of gene product information,
with a `!gpi-version: 1.2` header. `goa_human_sample.gpi` has 25 header lines and 9
data rows:

```text
UniProtKB	P01889	HLA-B	HLA class I histocompatibility antigen, B alpha chain	HLA-B|HLAB	protein	taxon:9606		HGNC:4932	db_subset=Swiss-Prot
```

In order the GPI fields are DB, DB Object ID, DB Object Symbol, DB Object Name, DB
Object Synonym(s), DB Object Type, Taxon, Parent Object ID (empty here), DB Xref(s)
and Properties. The file's own header block lists these names and cross-references
them to GAF column numbers. All nine rows are human proteins, with `db_subset=TrEMBL`
or `Swiss-Prot` in the final field.

### Things a reader must cope with

- **No column header row.** The first non-comment line is data; skip lines starting
  with `!` and rely on the 17 fixed positions. Splitting on tabs without dropping
  lines is fine because no field contains a tab.
- **Trailing empty fields matter.** The sample row above ends with two empty fields
  (columns 16 and 17). A parser that strips trailing tabs will see 15 fields instead of
  17; split on tab preserving empties.
- **Version differences.** One GAF here is 2.0 and the other 2.1. Column 4 is a
  free-text qualifier in both, such as `contributes_to`, while GAF 2.2 renames that
  position to Relation and allows values such as `involved_in`. Check the
  `!gaf-version` line before validating it.
- **Pipe-delimited lists inside fields.** Synonyms, multiple references and multiple
  With/From values use `|` inside a single tab-separated field, so splitting on tabs
  keeps them as one value.
- **Header lines are comments, not metadata rows.** Lines beginning with `!` describe
  the file, version, generation date and GO release; they must not be parsed as
  annotations. `gene_association.goa_yeast.1.gaf` is trimmed to 300 rows for testing
  and is not the full yeast annotation set.
- **GPI is not GAF.** GPI has 10 fields and describes gene products; it has no GO ID,
  evidence code or aspect columns.

## Sources

- [GO Annotation File (GAF) Format 2.1](https://geneontology.org/docs/go-annotation-file-gaf-format-2.1/):
  the 17 field definitions, versions and allowed values.
- [GO Annotation File (GAF) Format 2.0](https://geneontology.org/docs/go-annotation-file-gaf-format-2.0/):
  field definitions for the older file.
- [Gene Product Information (GPI) Format 1.2](https://geneontology.org/docs/gene-product-information-gpi-format-1.2/):
  the 10 GPI fields and file header.
- [GO annotations overview](https://geneontology.org/docs/go-annotations/):
  documentation index and download descriptions.
- [Biopython Tests/UniProt](https://github.com/biopython/biopython/tree/master/Tests):
  origin of the three files.
