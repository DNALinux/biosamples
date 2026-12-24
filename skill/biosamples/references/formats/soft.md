# GEO SOFT

SOFT (Simple Omnibus Format in Text) is NCBI GEO's platform/sample/series record
format: caret-tagged (`^PLATFORM =`, `!Sample_title =`) attribute lines arranged in
series/platform/sample blocks. Consumed by GEOquery in R, Bio.Geo and GEO mirror tools.

**Files here (6):**

```text
GSE16.txt                                                         2.8 KB
GSM645.txt                                                        2.9 KB
README.md                                                         5.9 KB
soft_ex_family.txt                                               22.5 KB
soft_ex_platform.txt                                              5.4 KB
soft_ex_series.txt                                                1.7 KB
```

**Where they come from:** `GSE16.txt`, `GSM645.txt`, `soft_ex_*` from [Biopython Tests/Geo](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** Spec: the [GEO SOFT documentation](https://www.ncbi.nlm.nih.gov/geo/info/soft.html).

## The format, records and tables

SOFT is line-oriented text. A line starting with `^` declares an entity:
`^SAMPLE=GSM804`, `^PLATFORM = Murine 15K long oligo array version 2.0`, or
`^SERIES=Bone_marrow_stromal_cells`. Lines starting with `!` set an attribute; the same
attribute can repeat, as `!Sample_author` does many times. Lines starting with `#`
define table columns or add comments, and data rows are tab-separated, optionally
enclosed between `!platform_table_begin`/`!platform_table_end` or
`!sample_table_begin`/`!sample_table_end`.

`GSE16.txt` has a single `^SAMPLE=GSM804` block. It has 67 lines, 5 `#` lines and a
5-column table with 20 data rows but no table begin/end markers:

```text
^SAMPLE=GSM804
!Sample_status = Public on Feb 12 2002
!Sample_title = CGH_Albertson_GM05296-001218
!Sample_organism = Homo sapiens
...
!Sample_platform_id = GPL28
!Sample_series_id = GSE16
#ID_REF = Unique row identifier, genome position order
#VALUE = aka LOG2RATIO, mean of log base 2 of LINEAR_RATIO
#LINEAR_RATIO = Mean of replicate Cy3/Cy5 ratios
#LOG2STDDEV = Standard deviation of VALUE
#NO_REPLICATES = Number of replicate spot measurements
ID_REF	VALUE	LINEAR_RATIO	LOG2STDDEV	NO_REPLICATES
1		1.047765	0.011853	3
2				0
```

Row 1 has empty VALUE while the other fields are filled; row 2 has only an ID and
NO_REPLICATES 0.

`GSM645.txt` is similarly a `^SAMPLE=GSM645` block with 57 lines, 14 `#` lines and a
14-column table of 20 data rows:

```text
^SAMPLE=GSM645
!Sample_title = Large Pre-BII cells 8b
!Sample_platform_id = GPL22
!Sample_series_id = GSE13
#ID_REF = Affymetrix Probe Set Identifier
...
ID_REF	Experiment Name	POSITIVE	NEGATIVE	PAIRS	PAIRS_USED	PAIRS_IN_AVG	...
IL2_at	RHMu8LarB	4	4	19	19	19	...
```

`soft_ex_series.txt` has only a `^SERIES=Bone_marrow_stromal_cells` block, 21 lines,
attributes such as `!Series_title`, `!Series_pubmed_id`, `!Series_contributor` and
`!Series_sample_id`, and no table. `soft_ex_platform.txt` has a `^PLATFORM` block with 6
`#` column definitions and a 6-column table of 20 data rows bounded by markers:

```text
^PLATFORM = Murine 15K long oligo array version 2.0
!Platform_title = Murine 15K long oligo array version 2.0
...
!platform_table_begin
ID	GB_ACC	Gene_Desc	Gene_Sym	SPOT_ID	SEQUENCE
1	U02079	nuclear factor of activated T-cells, cytoplasmic 2	Nfatc2		ACCTGGATGACGCAGCCACTTCAGAAAGCTGGGTTGGGACAGAAAGGTATATAGAGAGAAAATTTTGGAA
!platform_table_end
```

`soft_ex_family.txt` is a family file with five blocks: one `^PLATFORM`, three
`^SAMPLE` blocks (two control replicates and one triple-fusion transfected replicate)
and one `^SERIES`, 248 lines in all. It carries four marker-bounded tables, each with
20 data rows and 6 columns: one platform table and one table per sample.

### Things a reader must cope with

- **Two table styles.** Older files here (`GSE16.txt`, `GSM645.txt`) put the table
  directly after the `#` column definition lines, with no begin/end markers.
  `soft_ex_platform.txt` and `soft_ex_family.txt` bracket tables with
  `!..._table_begin` and `!..._table_end`. A parser must detect both and not treat the
  `#` lines as data.
- **Repeated attribute keys.** `!Sample_author`, `!Sample_description`,
  `!Platform_manufacture_protocol`, `!Series_contributor` and `!Series_sample_id`
  repeat; an attribute is a list of values, not a single string.
- **Trailing tabs and trailing whitespace.** `soft_ex_platform.txt` and
  `soft_ex_family.txt` have trailing tabs on some `^` and `!` lines and at
  `!platform_table_end`; `soft_ex_family.txt` even has
  `^SAMPLE = Control Embyronic Stem Cell Replicate 2` followed by a tab. Strip
  whitespace when matching entity names and marker lines.
- **Latin-1, not UTF-8.** `soft_ex_platform.txt` contains bytes 0xB5 (micro sign) and
  0xB0 (degree sign), and `soft_ex_family.txt` has 55 such bytes; they are encoded in
  Latin-1. Decoding as UTF-8 fails; decode as Latin-1 or replace invalid bytes.
- **Mixed line endings.** `GSE16.txt`, `GSM645.txt` and `soft_ex_family.txt` use CRLF;
  `soft_ex_platform.txt` and `soft_ex_series.txt` use LF.
- **The big family file is a document, not one table.** `soft_ex_family.txt` repeats
  `^PLATFORM` with the same title and then three sample blocks; the table header after
  each `!sample_table_begin` defines the columns for that sample only.
- **Blank fields are missing values.** In `GSE16.txt` row 2, adjacent tabs encode empty
  fields; `GSM645.txt` uses empty fields and `Undef` in the POS/NEG column. Do not
  collapse consecutive tabs.
- **File name versus content.** `GSE16.txt` contains only a `^SAMPLE=GSM804` block and
  has no `^SERIES` block; do not infer the entity type from the filename.

## Sources

- [NCBI GEO SOFT format documentation](https://www.ncbi.nlm.nih.gov/geo/info/soft.html):
  line prefixes, entity types, attributes and table markers.
- [NCBI GEO MINiML documentation](https://www.ncbi.nlm.nih.gov/geo/info/MINiML.html):
  the XML equivalent of the same records.
- [Biopython Tests/Geo](https://github.com/biopython/biopython/tree/master/Tests):
  origin of the SOFT files.
