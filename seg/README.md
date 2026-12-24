# SEG

.seg files list copy-number segments per sample for the IGV genome browser
(broad/continuous copy number tracks). Common output of GISTIC-style pipelines; the IGV
documentation formalised the format for CNV visualisation.

**Files here (2):**

```text
README.md                                                         4.5 KB
canFam2_hg18.seg                                                  8.1 KB
```

**Where they come from:** `canFam2_hg18.seg` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** Format reference: IGV [SEG documentation](https://software.broadinstitute.org/software/igv/SEG).

## The format, column by column

`canFam2_hg18.seg` is tab-delimited text with comment lines before a header line and
224 data rows. It opens with two comment lines that IGV reads as settings, then the
column names:

```text
#type=CNV
#track color="0,155,0" altColor="155,0,155"
SampleID	Chr	Start	End	ignore	Value
0123-A	chr5	66826484	67815025	1	0
0123-A	chr9	20028561	22275372	1	0
0123-A	chr3	147223916	157025307	1	1
```

There are six fields per row, all rows:

- Column 1, `SampleID`: the track or sample name. This file has five samples
  (`0123-A`, `0123-B-1`, `0123-C-1`, `0123-C-2`, `0123-C-3`) with 16, 34, 56, 45 and 73
  rows respectively.
- Column 2, `Chr`: chromosome (18 distinct names, from `chr1` to `chr22`).
- Columns 3 and 4, `Start` and `End`: integer coordinates, no commas. Examples include
  `66826484` to `67815025` and `483110` to `931519`.
- Column 5, `ignore`: present with value `1` on every row. IGV treats columns between
  the first four and the last as description fields.
- Column 6, `Value`: the numeric value. In this file the values are the integers `0`,
  `1`, `3` and `4`.

IGV's parser does not look at the column names: it takes column 0 as the sample,
column 1 as the chromosome, columns 2 and 3 as start and end, and the last column as
the value. Any columns from index 4 to the second-to-last become text in the popup
description. That is why the header here can call column 5 `ignore` and column 6
`Value` and still load. The `#type=CNV` line sets the data type to copy-number
variation (IGV's `DataType` enum has a `CNV` value); `#track` sets the track's colors.
The IGV docs describe the first four columns as track name, chromosome, start and end
and the last column as the value, with other columns ignored, and this file matches
that layout.

Rows are grouped by sample but not sorted by chromosome or position: the first
sample's rows begin on `chr5`, then `chr9`, `chr3`, `chr12`, `chr14`, `chr19`, `chr1`
and `chr4`. Coordinates are stored as start and end integers.

### Things a reader must cope with

- **Column names are ignored.** A generic SEG file often says `Sample`, `Chromosome`,
  `Start`, `End`, `Num_Probes`, `Segment_Mean`; this file says `SampleID`, `Chr`,
  `Start`, `End`, `ignore`, `Value`. Position matters, not the heading text.
- **The numeric column is the last column, not a fixed index 6.** Columns between
  column 4 and the last are treated as extra description fields, so a file with more
  annotation columns still has its value in the final column.
- **`#type=CNV` and `#track` are IGV directives, not data.** They use the `#` comment
  prefix and must be parsed as settings; the first line `#type=CNV` is matched
  case-insensitively by IGV's parser after uppercasing.
- **Values here are integers, not log ratios.** The four distinct values are 0, 1, 3
  and 4 across 224 segments. IGV's default display is a heatmap and can be recolored or
  rescaled; the `#track` colors in this file are `0,155,0` and `155,0,155`.
- **No header row is required to match the standard names, but a header row must still
  separate comments from data.** The parser reads past `#` lines and blank lines, then
  treats the next line as column headings, so a file without headings will treat the
  first data row as headings.

## Sources

- [IGV DataTracks documentation, SEG section](https://igv.org/doc/desktop/FileFormats/DataTracks/):
  tab-delimited text, first four columns and last numeric column, type and track lines.
- [IGV SEG documentation](https://software.broadinstitute.org/software/igv/SEG):
  segmented copy-number display in IGV.
- [IGV source `SegmentFileParser.java`](https://github.com/igvteam/igv/blob/main/src/main/java/org/igv/seg/SegmentFileParser.java):
  fixed column positions, last-column value, comment parsing for `#type` and `#track`,
  and the description columns.
- [IGV source `DataType.java`](https://github.com/igvteam/igv/blob/main/src/main/java/org/igv/track/DataType.java):
  the `CNV` data type.
