# BedGraph

BedGraph is BED with a fourth data-value column plus an optional
`track type=bedGraph` header — the modern replacement of the older Wiggle format for
dense per-coordinate numeric tracks (coverage, conservation, methylation). Rendered by
UCSC, IGV and deepTools; convertable into BigWig with `bedGraphToBigWig`.

**Files here (3):**

```text
README.md                                                         4.6 KB
test_stats.bedgraph                                              22.1 KB
track.bedgraph                                                    0.5 KB
```

**Where they come from:** `track.bedgraph` and `test_stats.bedgraph` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data) (`test/data/wig`).

**Reference files:** A BigWig made from a similar bedGraph exists in `bigwig/`. Informal spec: [UCSC format pages](https://genome.ucsc.edu/FAQ/FAQformat.html#format8).

## The format, four columns

A bedGraph file has an optional `track` definition line followed by
tab-separated data lines of four columns: chromosome, start, end, data value.
Coordinates are 0-based and half-open, as in BED. `track.bedgraph` states this
in its comment lines and shows the track line and the first intervals:

```text
# File for testing inference of bedgraph format from track line
# locus chr19:49302001-49304701
# refGene encodeRegions
# zero-based, half-open coords
track type=bedGraph name="BedGraph Format" description="BedGraph format" visibility=full color=200,100,0 altColor=0,100,200 priority=20
chr19	49302000	49302300	-1.0
chr19	49302300	49302600	-0.75
chr19	49302600	49302900	-0.50
```

The 9 data lines are consecutive 300-base intervals on `chr19` from 49302000 to
49304700, with values stepping from `-1.0` through `-0.5`, `0.0`, `0.5` to
`1.00`. The `track` line names the format (`type=bedGraph`), sets the display
mode (`visibility=full`), color and alternate color, and priority; its options
are space-separated on one line. Comment lines start with `#`.

`test_stats.bedgraph` has a bare `track name=test` line (no `type=bedGraph`) and
998 data lines. Every data line has the same coordinates, `chr1 0 1000`, with a
different value:

```text
track name=test
chr1	0	1000	0.15244511
chr1	0	1000	0.9837612
```

The values run from `0.0016608263` to `0.9998707` and are written with varying
decimal length (for example `0.15244511` and `0.9837612`). The file has no final
newline, while `track.bedgraph` does.

### Things a reader must cope with

- **Coordinate convention.** bedGraph uses 0-based, half-open coordinates
  (`49302000` to `49302300` is 300 bases). This differs from WIG, which is
  1-based.
- **Sorted, non-overlapping input.** The UCSC format description says the
  positions must be in numerical order and describes four-column BED intervals.
  `test_stats.bedgraph` instead repeats the identical interval `chr1 0 1000` 998
  times, so it is not a sorted set of disjoint intervals as a browser or
  `bedGraphToBigWig` would normally expect. `track.bedgraph` is a sorted,
  contiguous track.
- **`track` line is not uniform.** `track.bedgraph` has the full
  `track type=bedGraph name=... description=... visibility=full color=...
  altColor=... priority=20` definition, and the UCSC page says `type=bedGraph` is
  required. `test_stats.bedgraph` uses only `track name=test`. A parser should
  ignore `track`, `browser` and `#` lines and read the four data columns.
- **Mixed line kinds.** Comments (`#`), a `track` line and data lines can share
  the file; `track.bedgraph` has four comment lines before the track line, and
  `test_stats.bedgraph` has none.
- **Numeric values.** Values are real numbers and can be negative, zero or
  positive (`-1.0`, `0.0`, `1.00` in `track.bedgraph`). They are not scores on
  the 0 to 1000 BED scale.
- **Trailing newline.** `test_stats.bedgraph` ends without a newline after its
  last value; `track.bedgraph` ends with one. Do not rely on a final newline to
  terminate the last record.
- **No type declaration in `test_stats.bedgraph`.** With no `type=bedGraph`
  attribute, format inference has to come from the four-column layout (the
  comment in `track.bedgraph` explicitly says it is for testing format
  inference from the track line).

## Sources

- [UCSC bedGraph format](https://genome.ucsc.edu/goldenPath/help/bedgraph.html):
  the four-column BED layout, 0-based half-open coordinates, track line and
  `type=bedGraph` requirement, data values and sorting.
- [UCSC bigWig format](https://genome.ucsc.edu/goldenPath/help/bigWig.html):
  converting bedGraph text to the indexed binary bigWig format.
- [UCSC format FAQ](https://genome.ucsc.edu/FAQ/FAQformat.html): the general
  format list, including the bedGraph entry.
