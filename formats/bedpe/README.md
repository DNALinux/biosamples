# BEDPE

BEDPE (from bedtools, ~2010) extends BED to pairs of genome intervals — designed for
translocation-style structural variants and 3D-genome contacts; the `.hic` and arc
interaction track ecosystems consume similar data. This folder also holds an IGV
'interact' track file (Tab-delimited with header).

**Files here (3):**

```text
README.md                                                         5.9 KB
interactExample1.txt                                              1.2 KB
interleaved_chrs.bedpe                                            7.6 KB
```

**Where they come from:** `interleaved_chrs.bedpe` and `interactExample1.txt` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** Spec: [bedtools BEDPE page](https://bedtools.readthedocs.io/en/latest/content/general-usage.html).

## The format, paired intervals

The folder holds two different paired-interval formats: bedtools BEDPE
(`interleaved_chrs.bedpe`) and an IGV `interact` track
(`interactExample1.txt`).

### bedtools BEDPE

A BEDPE record has ten tab-separated columns: two intervals, a name, a score
and one strand per end. This is the first line of `interleaved_chrs.bedpe`:

```text
chr5	135399049	135399149	chr5	135398825	135398922	VH01587:178:2223JJ7NX:1:1102:64658:6900	255	-	+
```

| Column | Value | Meaning |
|---|---|---|
| 1 | `chr5` | chrom1 |
| 2 | `135399049` | start1, 0-based |
| 3 | `135399149` | end1 |
| 4 | `chr5` | chrom2 |
| 5 | `135398825` | start2, 0-based |
| 6 | `135398922` | end2 |
| 7 | `VH01587:178:2223JJ7NX:1:1102:64658:6900` | name |
| 8 | `255` | score |
| 9 | `-` | strand1 |
| 10 | `+` | strand2 |

Coordinates follow BED: start is 0-based and end is exclusive. The file has 77
data rows, a trailing blank line (so the file ends with two newlines), and no
header. All names are Illumina read names and all scores are `255`. The strand
pairs are `+ -` on 58 rows and `- +` on 19 rows. 67 rows pair `chr5` with
`chr5`, and 10 rows in the middle of the file (rows 38 to 47) pair the scaffold
`chr5_GL456354v1_random` with itself:

```text
chr5_GL456354v1_random	139739	139837	chr5_GL456354v1_random	178521	178615	VH01587:178:2223JJ7NX:1:2309:25575:4310	255	+	-
```

The rows are not sorted by chromosome or coordinate: the
`chr5_GL456354v1_random` block interrupts the `chr5` rows, and start1 moves back
and forth within `chr5`.

### IGV interact format

`interactExample1.txt` is an IGV interaction track, not BEDPE. It has one
`track` line, one `browser position` line, a `#chrom ...` header line naming 18
columns, and four data lines. Fields are separated by runs of spaces, not tabs:

```text
track type=interact name="interact Example One" description="An interact file" interactDirectional=true maxHeightPixels=200:100:50 visibility=full
browser position chr12:40,560,500-40,660,499 
#chrom  chromStart  chromEnd  name  score  value  exp  color  sourceChrom  sourceStart  sourceEnd  sourceName  sourceStrand  targetChrom  targetStart  targetEnd  targetName  targetStrand
chr12    40572709      40618813        rs7974522/LRRK2/muscleSkeletal  0       0.624   muscleSkeletal  #7A67EE  chr12 40572709        40572710  rs7974522       .       chr12   40618812        40618813  LRRK2   +
```

The 18 columns are `chrom`, `chromStart`, `chromEnd`, `name`, `score`, `value`,
`exp`, `color`, `sourceChrom`, `sourceStart`, `sourceEnd`, `sourceName`,
`sourceStrand`, `targetChrom`, `targetStart`, `targetEnd`, `targetName` and
`targetStrand`. In this row the feature spans `chr12:40572709-40618813`, the
source is the single base `40572709-40572710` named `rs7974522` with strand `.`,
and the target is `40618812-40618813` named `LRRK2` with strand `+`. The four
rows have names composed of an rsID, `LRRK2` and a tissue (`muscleSkeletal`,
`nerveTibial`, `lung`), values `0.624`, `0.624`, `0.625` and `1.839`, colors
`#7A67EE`, `#7A67EE`, `#FFD700` and `#9ACD32`, and source strand `.` throughout.
The `browser position` line uses commas as thousands separators in coordinates.

### Things a reader must cope with

- **Two formats, two syntaxes.** `interleaved_chrs.bedpe` is tab-separated
  10-column BEDPE with no header; `interactExample1.txt` is space-padded
  18-column IGV interact with `track`, `browser` and `#chrom` header lines. A
  tab split of `interactExample1.txt` gives one field per data line, and a space
  split of BEDPE happens to work only because BEDPE names here contain no
  spaces.
- **BEDPE coordinate base.** BEDPE uses BED's 0-based start and exclusive end.
  A start of `135399049` and end of `135399149` spans 100 bases.
- **Not sorted; chromosomes interleaved.** `interleaved_chrs.bedpe` has a block
  of `chr5_GL456354v1_random` rows in the middle of `chr5` rows, and start
  positions are not monotonic. Tools that assume sorted input need sorting first.
- **Strands.** BEDPE has two strand columns (strand1, strand2); the rows here
  use `+ -` and `- +` only. In the interact file, `sourceStrand` is `.` and
  `targetStrand` is `+`.
- **Long identifiers.** BEDPE names are full Illumina read names such as
  `VH01587:178:2223JJ7NX:1:1102:64658:6900`; they contain colons and are not
  numeric.
- **Trailing blank line.** `interleaved_chrs.bedpe` has 78 lines for 77 data
  rows because of a final empty line; a line-oriented loop must skip it.
- **Header details in interact.** The header line starts with `#chrom`, the
  `browser position` line uses thousands separators, and the `exp` column holds
  tissue names rather than a number.

## Sources

- [bedtools BEDPE format](https://bedtools.readthedocs.io/en/latest/content/general-usage.html#bedpe-format):
  the ten BEDPE columns, paired strands and 0-based start / one-based end
  (0-based half-open) coordinate convention.
- [IGV interactions](https://software.broadinstitute.org/software/igv/interaction):
  the IGV interact track format, its `track` line and column layout.
- [IGV test data](https://github.com/igvteam/igv/tree/main/test/data): the
  source of both files.
