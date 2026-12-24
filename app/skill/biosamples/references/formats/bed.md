# BED

BED (Browser Extensible Data) is the UCSC Genome Browser's tab-delimited interval
format (chrom, start, end are the first three mandatory columns; bedN adds name/score,
thick blocks and RGB colour, with bed12 supporting the 12-field form from the 2002-era
browser). Adopted wholesale by the ENCODE project and by bedtools/aquarius-style
toolkits; used for intersect/merge/slop operations everywhere.

**Files here (4):**

```text
README.md                                                         5.6 KB
bed12.bed                                                         0.1 KB
bigbedtest.bed                                                    0.2 KB
dna_rna.bed                                                       0.4 KB
```

**Where they come from:** `bed12.bed`, `bed3.bed`… variant examples from [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests); `bigbedtest.bed` and `dna_rna.bed` from the same set.

**Reference files:** The `as/` folder holds the bed12/bed3 BigBed schema declarations matching some of these files. Informal spec: [UCSC bedTrackMeets](https://genome.ucsc.edu/FAQ/FAQformat.html#format1).

## The format, 3 to 12 columns

BED is tab-delimited, with three required columns and up to nine optional ones.
Coordinates are 0-based and half-open: `chromStart` is the first base (numbered
0 for the first base of a chromosome) and `chromEnd` is not included, so the
length is `chromEnd - chromStart`. `bed12.bed` has two BED12 records. This is
its first line:

```text
chr22	1000	5000	mRNA1	960	+	1200	4900	255,0,0	2	567,488,	0,3512,
```

| Column | Value | Meaning |
|---|---|---|
| 1 | `chr22` | chromosome |
| 2 | `1000` | chromStart, 0-based |
| 3 | `5000` | chromEnd, exclusive |
| 4 | `mRNA1` | name |
| 5 | `960` | score (0 to 1000) |
| 6 | `+` | strand |
| 7 | `1200` | thickStart |
| 8 | `4900` | thickEnd |
| 9 | `255,0,0` | itemRgb (red) |
| 10 | `2` | blockCount |
| 11 | `567,488,` | blockSizes |
| 12 | `0,3512,` | blockStarts, relative to chromStart |

The region is 4000 bases long (`5000 - 1000`). Its two blocks are 567 and 488
bases, start at offsets 0 and 3512, and the second block ends at
`1000 + 3512 + 488 = 5000`, the chromEnd. The thick region (`1200` to `4900`)
is the part drawn thickly (for example a coding region). The second line,
`mRNA2`, is on the minus strand (`-`), with chromStart 2000, chromEnd 6000,
thickStart 2300, thickEnd 5960, itemRgb `0,255,0`, two blocks `433,399,` at
`0,3601,` (which again fills 4000 bases).

`dna_rna.bed` has four BED12 records on `chr3` with names `NR_046654.1`,
`NR_046654.1_modified`, `NR_111921.1` and `NR_111921.1_modified`; the `_modified`
rows have five blocks where the original has three. In all four, `thickStart`
equals `chromStart` and `thickEnd` equals `chromEnd`, and itemRgb is `0`. For
example, the first line spans 42530895 to 42532606 (1711 bases), has three
blocks of 63, 75 and 43 bases at offsets `0,1125,1668,`, and the last block ends
at 1711.

`bigbedtest.bed` has 8 records with six columns (chrom, start, end, name, score,
strand). Its first four lines are:

```text
chr1	10	100	name1	1	+
chr1	29	39	name2	2	-
chr1	200	300	name3	3	+
chr2	50	50	name4	6	+
```

Three of its records have zero length (`chr2 50 50`, `chr2 220 220` and
`chr3 0 0`), and the eighth line uses spaces rather than tabs:

```text
chr3    0       0       name8   7       -
```

### Things a reader must cope with

- **0-based, half-open coordinates.** BED starts at 0 and excludes the end base;
  GFF/GTF/EMBL/GenBank are 1-based inclusive and wiggle is 1-based fully closed.
  Converting between them needs a base offset.
- **Mixed delimiters.** The BED convention is tab-delimited, but the last line
  of `bigbedtest.bed` is space-separated (`chr3    0       0       name8   7       -`).
  Splitting on tabs gives one field for that line; whitespace splitting gives
  six. The data lines in this folder otherwise use tabs.
- **Zero-length records.** `bigbedtest.bed` includes intervals where start equals
  end (`chr2 50 50`, `chr2 220 220`, `chr3 0 0`). Some tools reject or ignore
  zero-length BED intervals.
- **Optional columns change the format.** `bigbedtest.bed` is BED6; `bed12.bed`
  and `dna_rna.bed` are BED12. Column 4 is `name` in BED4 to BED12, but the
  fourth column of a bedGraph is a numeric dataValue, so the same position means
  different things across formats. There is no header line here to declare the
  variant; the number of columns and the block columns identify BED12.
- **Block fields.** In BED12, `blockSizes` and `blockStarts` are comma-separated
  lists that may end with a trailing comma (`567,488,`), must match `blockCount`
  in length, and `blockStarts` are relative to `chromStart` (the first block
  starts at 0). The last block start plus its size must equal
  `chromEnd - chromStart`.
- **`itemRgb`.** It is either `0` (no per-item color, as in `dna_rna.bed`) or an
  `R,G,B` triple such as `255,0,0` and `0,255,0` (in `bed12.bed`). It is not
  a single integer color.
- **No track or browser lines.** All three files start directly with data.
- **File name versus content.** `bigbedtest.bed` is plain text BED6, not a
  bigBed binary; BigBed files are binary and belong in the `bigbed/` folder.

## Sources

- [UCSC BED format FAQ](https://genome.ucsc.edu/FAQ/FAQformat.html#format1):
  the three required and nine optional BED fields, 0-based half-open
  coordinates, thickStart/thickEnd, itemRgb, blockCount, blockSizes and
  blockStarts.
- [UCSC bigBed format](https://genome.ucsc.edu/goldenPath/help/bigBed.html):
  the binary indexed container and its BED schemas.
- [bedtools BED format](https://bedtools.readthedocs.io/en/latest/content/general-usage.html#bed-format):
  BED fields and BED6/BED12 conventions.
