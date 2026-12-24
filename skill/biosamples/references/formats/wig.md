# Wiggle

Wiggle (WIG) encodes continuous-value tracks: `fixedStep`/`variableStep` blocks of
per-position values introduced with the UCSC genome browser in 2002. Largely superseded by
BigWig (which was built to hold the very same data but indexed and binary), it is still
produced by some pipelines and needed as the input of `wigToBigWig`.

**Files here (3):**

```text
README.md                                                         5.7 KB
dm3_var_sample.wig                                              218.0 KB
test_fixedStep.wig                                                0.2 KB
```

**Where they come from:** `test_fixedStep.wig` (small fixedStep example) and the multi-chromosome Drosophila dataset `dm3_var_sample.wig` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** Matching BigWig conversions are in `bigwig/`; IGV TDF versions in `tdf/`. Informal spec: [UCSC WIG page](https://genome.ucsc.edu/goldenPath/help/wiggle.html).

## The format, two step modes

Wiggle is a text track format. After an optional `track` line, data is grouped
into sections introduced by a `fixedStep` or `variableStep` declaration line.
Each data line holds one numeric value (fixedStep) or a position and a value
(variableStep). Positions are 1-based and fully closed: the UCSC documentation
says wiggle is the only UCSC format that uses 1-based coordinates.

`test_fixedStep.wig` is a complete small fixedStep file (its first five lines):

```text
track type=wiggle_0 name="fixedStep" description="fixedStep format" visibility=full 
fixedStep chrom=chr19 start=5930740 step=1
1000
900
800
```

The declaration `fixedStep chrom=chr19 start=5930740 step=1` sets the chromosome
and the first position (5930740), and `step=1` means each following value moves
one base. The file has 10 value lines, `1000` down to `100`, so the values cover
positions 5930740 to 5930749. There is no position column on the data lines;
each line is just the value. The `track` line has a trailing space, the last
data line is `100`, and the file ends with a line containing a single space and
no newline.

`dm3_var_sample.wig` is a multi-chromosome variableStep file. It starts:

```text
track type="wiggle_0" name="var" description="var" genome="dm3" visibility=dense color=200,100,0 altColor=0,100,200 priority=20 
variableStep chrom=chr3R
2 0.925
41 0.914
81 0.901
120 0.882
158 0.85
197 0.792
237 0.765
276 0.742
```

Here each data line has two space-separated fields: a position and a value. The
positions jump (2, 41, 81, 120, ...), which is what variableStep is for. The file
has 13 `variableStep` sections in this order: `chr3R`, `chr3L`, `chr2L`, `chrX`,
`chr2R`, `chrU`, `chr4`, `chr2RHet`, `chr3LHet`, `chr3RHet`, `chrYHet`,
`chrXHet`, `chr2LHet`. In total it has 14900 data lines. The first section
(`chr3R`) has 3434 values from position 2 to 27892568. Some section sizes are
much smaller: `chr2LHet` has 3 values, `chrXHet` has 5 and `chrYHet` has 10.
Values include negative numbers, zero and positive numbers (overall from -1.392
to 2.654). Positions are sorted ascending inside each section.

Neither file sets `span`. The UCSC documentation gives `span` a default of 1,
so each value covers one base in these files. A `fixedStep` declaration has
`chrom`, `start`, `step` and an optional `span`; a `variableStep` declaration has
`chrom` and an optional `span`.

### Things a reader must cope with

- **1-based coordinates.** Both `fixedStep start=` and `variableStep` positions
  are 1-based, and a `span` of 1 covers one base. This is the opposite of BED,
  bedGraph and peak files, which are 0-based half-open.
- **Section state.** `chrom` belongs to the declaration line and applies to
  all following data lines until the next declaration; data lines carry no
  chromosome name. A `fixedStep` section has no positions on its data lines:
  compute them from `start`, `step` and the row index. A `variableStep` section
  has explicit positions and arbitrary gaps.
- **`span` and `step` defaults.** Neither file writes `span`, so the default of
  1 applies. `test_fixedStep.wig` has `step=1`; the variableStep file has no
  step and its position gaps vary. If `span` is present, each value covers
  `span` consecutive bases; do not assume every value is one base in other
  files.
- **Whitespace-only and non-newline-terminated lines.**
  `test_fixedStep.wig` ends with a line containing a single space and no
  newline, and its `track` line has a trailing space. A parser must not treat
  that final whitespace-only line as a data value or as an error.
- **Track line quoting.** `test_fixedStep.wig` writes `type=wiggle_0` and
  unquoted values; `dm3_var_sample.wig` writes `type="wiggle_0"` and adds
  `genome="dm3"`. Both have trailing spaces. Track attributes are not parsed
  the same way across these files.
- **Section order and sort.** `dm3_var_sample.wig` groups by chromosome and
  sorts positions within each section, but the chromosome order in the file is
  not a natural chromosome order (it starts `chr3R`, then `chr3L`, `chr2L`,
  `chrX`, ...). A reader should key on each declaration rather than assume one
  global sorted order.
- **Value range.** Wiggle values are arbitrary real numbers; `dm3_var_sample.wig`
  includes negatives (down to -1.392), zero and positives (up to 2.654). They
  are not clamped to a 0 to 1000 display score.

## Sources

- [UCSC Wiggle format](https://genome.ucsc.edu/goldenPath/help/wiggle.html):
  fixedStep and variableStep declarations, `span` and `step`, the 1-based
  coordinate convention and the track line.
- [UCSC bigWig format](https://genome.ucsc.edu/goldenPath/help/bigWig.html):
  the binary indexed alternative and `wigToBigWig` conversion.
- [UCSC format FAQ, WIG entry](https://genome.ucsc.edu/FAQ/FAQformat.html#format6):
  the WIG format listing alongside other UCSC data formats.
