# ENCODE peak formats

narrowPeak, broadPeak and gappedPeak are the ENCODE project's summit-file formats
(from the 2010s TF/dnase pipeline, MACS2/SICER outputs): chrom/start/end, score,
statistic and (in narrowPeak) fold-enrichment and q-value; gappedPeak adds block columns
for gapped peaks. Consumed by MACS2, bedtools intersect, IGV bigBed tracks (see
`bigbed/bigNarrowPeak.bb`) and pybedtools.

**Files here (4):**

```text
README.md                                                         6.4 KB
broadPeak.bed                                                     0.3 KB
gappedPeak.bed                                                    0.1 KB
narrowPeak.bed                                                    0.3 KB
```

**Where they come from:** `narrowPeak.bed`, `broadPeak.bed`, `gappedPeak.bed` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** A bigBed of the narrowPeak schema is in `bigbed/`; the autoSQL definitions ship with UCSC's kent tools. Format: [ENCODE broadPeak/narrowPeak pages](https://genome.ucsc.edu/FAQ/FAQformat.html#format13).

## The format, three ENCODE peak variants

The three files are BED-based ENCODE peak formats: narrowPeak is BED6+4 (10
columns), broadPeak is BED6+3 (9 columns) and gappedPeak is BED12+3 (15
columns). Coordinates are 0-based and half-open, as in BED. All three have a
`track` line and data lines whose fields are separated by spaces or a mix of
tabs and spaces, rather than consistently by tabs.

**narrowPeak** (`narrowPeak.bed`) has 3 data rows and 10 columns: chrom,
chromStart, chromEnd, name, score, strand, signalValue, pValue, qValue, peak.
This is the file:

```text
track type=narrowPeak visibility=3 db=hg19 name="nPk" description="ENCODE narrowPeak Example"
browser position chr1:9356000-9365000
chr1    9356548 9356648 .       0       .       182     5.0945  -1  50
chr1    9358722 9358822 .       0       .       91      4.6052  -1  40
chr1    9361082 9361182 .       0       .       182     9.2103  -1  75
```

For the first row, the peak spans `chr1:9356548-9356648` (100 bases), has no
name (`.`), score `0`, strand `.`, signalValue `182`, pValue `5.0945`, qValue
`-1` and peak `50`. The `peak` value is a 0-based offset from `chromStart`, so
the point source is at 9356548 + 50 = 9356598. The other rows have pValues
`4.6052` and `9.2103`, qValue `-1`, and peak offsets `40` and `75`.

**broadPeak** (`broadPeak.bed`) has 3 data rows and 9 columns: chrom,
chromStart, chromEnd, name, score, strand, signalValue, pValue, qValue. The
first data row is:

```text
chr1	798256	798454 	.	116	.	4.89716 3.70716 -1
```

Read as whitespace-separated fields, it is `chr1`, start `798256`, end `798454`
(length 198), name `.`, score `116`, strand `.`, signalValue `4.89716`, pValue
`3.70716`, qValue `-1`. Columns 1 to 6 are tab-separated, and the last three
values share the final tab field separated by spaces; there is also a trailing
space after `798454`. The other rows have scores `103` and `107`, signalValues
`2.46426` and `3.22803`, pValues `1.54117` and `2.12614`, and qValue `-1`.

**gappedPeak** (`gappedPeak.bed`) has one `track` line and one data row of 15
columns: chrom, chromStart, chromEnd, name, score, strand, thickStart,
thickEnd, itemRgb, blockCount, blockSizes, blockStarts, signalValue, pValue,
qValue:

```text
track name=gappedPeakExample type=gappedPeak
chr1 171000 171600 Anon_peak_1 55 . 0 0 0 2 400,100 0,500 4.04761 7.53255 5.52807
```

The peak spans `chr1:171000-171600` (600 bases), score `55`, strand `.`,
thickStart and thickEnd are `0` and `0` (the format says they are not used in
gappedPeak), itemRgb `0`, blockCount `2`, blockSizes `400,100`, blockStarts
`0,500` (so the last block ends at 500 + 100 = 600, which is chromEnd minus
chromStart), signalValue `4.04761`, pValue `7.53255`, qValue `5.52807`.

The track lines differ: narrowPeak and broadPeak have `type=...`,
`visibility=3`, `db=hg19`, `name` and `description`, and narrowPeak also has a
`browser position` line; gappedPeak has only `name` and `type`.

### Things a reader must cope with

- **Delimiter inconsistencies.** `narrowPeak.bed` and `gappedPeak.bed` use runs
  of spaces on data lines; `broadPeak.bed` mixes tabs and spaces and has a
  trailing space after the end coordinate on its first row. Split data lines on
  whitespace, not tabs, and trim fields.
- **Header lines.** `track` lines and `browser position` lines are not data.
  `gappedPeak.bed` has only a `track` line; narrowPeak and broadPeak also have a
  `browser position` line. The track line attributes are not identical across
  the variants.
- **The formats differ in column count.** narrowPeak has 10 columns (BED6+4),
  broadPeak has 9 (BED6+3), gappedPeak has 15 (BED12+3). The `.bed` extension
  does not tell you which; the track `type=` and column count do.
- **0-based half-open coordinates.** `narrowPeak` spans 9356548 to 9356648, a
  100-base interval. The `peak` column in narrowPeak is a 0-based offset from
  `chromStart`, not a chromosome coordinate; use -1 if no point source is
  called (the spec says so, although here all three peaks have positive values).
- **qValue `-1`.** Both narrowPeak and broadPeak rows here have qValue `-1`;
  the ENCODE definition says -1 means no qValue was assigned. Do not treat it
  as a log10 value.
- **gappedPeak block fields.** In gappedPeak the block sizes and starts are
  comma-separated without a trailing comma (`400,100` and `0,500`), unlike the
  trailing commas in the BED12 file `bed/bed12.bed`. The block starts are
  relative to `chromStart`. thickStart, thickEnd and itemRgb are 0 in this row.
- **Score placeholders.** narrowPeak rows have score `0`, name `.` and strand
  `.`; gappedPeak has a numeric score `55` and name `Anon_peak_1`; broadPeak
  scores are 116, 103 and 107.

## Sources

- [UCSC ENCODE narrowPeak format](https://genome.ucsc.edu/FAQ/FAQformat.html#format12):
  the BED6+4 columns, `signalValue`, `pValue`, `qValue` and `peak`.
- [UCSC ENCODE broadPeak format](https://genome.ucsc.edu/FAQ/FAQformat.html#format13):
  the BED6+3 columns and the `-1` convention for unassigned pValue/qValue.
- [UCSC ENCODE gappedPeak format](https://genome.ucsc.edu/FAQ/FAQformat.html#format14):
  the BED12+3 columns, blocked layout and the unused thickStart/thickEnd
  fields.
- [UCSC bigNarrowPeak format](https://genome.ucsc.edu/goldenPath/help/bigNarrowPeak.html):
  the indexed bigBed variant of narrowPeak.
- [ENCODE file formats](https://www.encodeproject.org/help/file-formats/):
  ENCODE's file-format notes for peak calls.
