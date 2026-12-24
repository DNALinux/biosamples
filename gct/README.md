# GCT

.gct (GeneCluster Text) came out of the Broad Institute/GenePattern ecosystem
(Golub/Broad 2003): a two-row-header matrix of expression values (Name, Description,
sample columns). Still consumed by GenePattern, IGV heatmaps, GSVA and cBioPortal style
tools.

**Files here (3):**

```text
README.md                                                         5.1 KB
affy_human.gct                                                    5.3 KB
igv_test2.gct                                                     0.3 KB
```

**Where they come from:** `affy_human.gct`, `igv_test2.gct` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** Format reference: GenePattern [GCT file documentation](https://software.broadinstitute.org/cancer/software/genepattern/file-formats-guide#GCT).

## The format, row by row

Both files have three header lines before the data: a version line, a dimensions line
and a column-header line, all tab-delimited. `affy_human.gct` starts with `#1.2`:

```text
#1.2
75	7
Name	Description	ALL_20414_B-cell	ALL_549_B-cell	ALL_19881_T-cell	ALL_14402_T-cell	AML_12	AML_14	AML_1
1002_f_at	chr10:96721945-96721970///chr10:96730960-96731100///chr10:96735813-96735838	1388	775	1889	840	1508	2204	573
1003_s_at	chr11:118269955-118270550	695	574	674	641	764	670	589
```

The version line is `#1.2`; the next line gives rows and columns (`75` and `7`); the
third line has two fixed columns (`Name` and `Description`) and one column per sample.
Each data row has a probe or gene identifier in column 1, a description in column 2
(here a chromosome interval, or several intervals joined by `///`), and one numeric
value per sample column. The values in `affy_human.gct` range from `-1012` to `7706`,
and there are 72 data rows over 7 sample columns.

`igv_test2.gct` uses `#1.3` and the same three-line layout, but its dimension line is
`10\t1` and its column headings are uppercase (`NAME`, `DESCRIPTION`, `TEST`):

```text
#1.3
10	1
NAME	DESCRIPTION	TEST
ABL	|@chr3:1238349-1239349|	5
TOL	|@chromosome3:1238349-1239349|	5
TOL	|@chr5:1238349-1239349|	5
```

Here the description column uses IGV's explicit-locus convention `|@locus|` (the
source's `LOCUS_START_DELIMITER` is `|@` and the end delimiter is `|`). The file has 10
rows and 1 sample column; nine of the rows are named `TOL`, each pointing at a
different chromosome (including `chromosome3` and `CHR7` alongside `chr3` and `chr5`).
The single value column is `TEST`, and all ten values are `5`. The `|@...|`
descriptions are how IGV maps probes to genomic loci when no separate probe-to-locus
BED file is supplied.

### Things a reader must cope with

- **Declared dimensions can disagree with the rows.** `affy_human.gct` line 2 says
  `75	7`, but the file has 72 data rows of 9 tab-separated fields (2 label columns
  plus 7 samples). The line count is 75 only if the three header lines are included.
  IGV's GCT parser reads two header lines and then treats the third line as column
  headings; it does not enforce the declared row count.
- **Version line.** `affy_human.gct` says `#1.2` and `igv_test2.gct` says `#1.3`.
  IGV's `ExpressionFileParser.isGCT` checks for exactly `#1.2` on the first line, so a
  `#1.3` file is classified through its `.gct` extension instead. Both files put the
  dimensions on line 2 and the column headings on line 3.
- **Header spelling is not standardized.** `affy_human.gct` uses `Name` and
  `Description`; `igv_test2.gct` uses `NAME` and `DESCRIPTION`. Row identifiers may
  repeat: nine rows in `igv_test2.gct` are named `TOL`.
- **Descriptions can hold multiple loci or IGV locus syntax.** `affy_human.gct` joins
  three intervals with `///` in its first row; `igv_test2.gct` wraps a locus in
  `|@...|` and uses both `chromosome3` and `CHR7`, which a genome's chromosome-name
  normalization has to resolve.
- **Trailing tabs occur in the `#1.2` file.** Lines 1 and 2 of `affy_human.gct` end
  with tabs after the version and the two dimension numbers; splitting on tabs gives
  empty fields after the header values. Data rows have no trailing tab and consistently
  9 fields.
- **Values can be negative and are plain floats.** `affy_human.gct` includes negative
  expression values down to `-1012` alongside positive values up to `7706`; there is
  no missing-value sentinel in this file.

## Sources

- [GenePattern file formats guide, GCT](https://software.broadinstitute.org/cancer/software/genepattern/file-formats-guide#GCT):
  the `#1.2` header, data-row and data-column counts, and the two fixed columns (`Name`
  and `Description`) for GCT expression files.
- [IGV `ExpressionFileParser.java`](https://github.com/igvteam/igv/blob/main/src/main/java/org/igv/data/expression/ExpressionFileParser.java):
  GCT header handling, two fixed columns, data column starting at column 3, the `#1.2`
  check in `isGCT`, and NaN for non-numeric cells.
- [IGV `GeneToLocusHelper.java`](https://github.com/igvteam/igv/blob/main/src/main/java/org/igv/data/expression/GeneToLocusHelper.java):
  the `|@locus|` convention in the description column.
- [IGV `igvtools` documentation](https://igv.org/doc/desktop/UserGuide/tools/igvtools_ui/):
  GCT listed as a `toTDF` input format and probe-to-locus mapping.
