# Affymetrix CEL

CEL files (Affy, since the 1990s) store per-probe cell intensities: version-3 CELs
are plain ASCII, version-4 are binary; Bioconductor's `affy`/`oligo`/`limma` and Genomic
Ranges tools compute expression over them. `GSM188012.CEL` is a public GEO array, the
smaller v3/v4 examples show both headers.

**Files here (2):**

```text
GSM188012.CEL                                                   11.68 MB
README.md                                                         3.7 KB
```

**Where they come from:** `GSM188012.CEL` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); v3/v4 examples from [Biopython Tests/Affy](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file. Format: the [Affymetrix CEL spec](https://affymetrix.com/).

## The format, what this file contains

`GSM188012.CEL` is 12,246,729 bytes of ASCII text with CRLF line endings. It is a
single tab-separated table, no stanzas and no binary header. The first line names five
columns:

```text
x	y	lux	avg	type
  0	  0	241.3	28.2	 16
  1	  0	10834.8	1384.4	 16
  2	  0	219.0	24.5	 16
```

There are 506,944 data rows after the header, which is 712 times 712. The `x` column
runs from 0 to 711 and the `y` column runs from 0 to 711; the rows are ordered with
`y = 0` across all 712 x positions, then `y = 1`, and so on to the last row:

```text
710	711	9177.3	1056.3	 16
711	711	437.8	35.4	 16
```

The `lux` values range from 66.3 to 23,087.8 and `avg` from 5.3 to 6,855.6. The `type`
column is a small integer: 503,030 rows have `16`, 3,912 have `12` and 2 have `9`.

This file does not contain the `[CEL]`, `[HEADER]` or `[INTENSITY]` section headers of
the Affymetrix version-3 text CEL format, and it is not the version-4 binary format; it
is a plain grid export with five columns. Also, despite the top section's note about
smaller v3/v4 examples, only `GSM188012.CEL` and this README are present in this
folder. Code that dispatches on CEL format should inspect the first bytes and header
lines rather than assume this file uses v3 or v4 structure.

### Things a reader must cope with

- **Text and CRLF.** The file is ASCII with `\r\n` line endings and a header line.
  Splitting on `\n` leaves a trailing `\r` on the last field, so strip fields before
  converting `type` to integer.
- **Fixed grid, padded coordinates.** `x` and `y` are printed with leading spaces
  (`  0`, ` 10`), and fields are tab-separated. Do not use fixed character columns;
  split on tab and strip.
- **712 by 712, not 711 by 711.** Coordinates are zero-based and inclusive, so the grid
  has 712 columns and 712 rows and 506,944 cells. Reading only 711 values per axis
  drops a row and a column.
- **Row order is y-major.** Consecutive rows change `x` from 0 to 711 while `y` stays
  fixed; reshape accordingly, or index by `(x, y)` rather than assuming the file order.
- **Three cell types.** `type` is not constant: values 9, 12 and 16 appear, with 16
  almost everywhere. A reader that ignores the column loses that classification.
- **No standard CEL metadata.** There is no DatHeader, algorithm string, chip type or
  probe pairing in the file; it cannot supply array annotation or a full CEL header.

## Sources

- [NCBI GEO, GSM188012](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSM188012):
  GEO sample record for the array named by the file.
- [Bioconductor affy package](https://bioconductor.org/packages/release/bioc/html/affy.html):
  tools and documentation for Affymetrix CEL files.
- [affy package vignette](https://bioconductor.org/packages/release/bioc/vignettes/affy/inst/doc/affy.pdf):
  reading and summarising Affymetrix CEL data.
- [Py4Bio sample files](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples):
  origin of `GSM188012.CEL`.
