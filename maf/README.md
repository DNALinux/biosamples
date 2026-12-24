# MAF

MAF (Multiple Alignment Format) is the UCSC format for multiple alignments —
scored blocks of aligned species rows with coordinates per genome, emitted by the multiz/
chain-net comparative pipeline (2003) and by LASTZ/LAST alignments. Served as `.maf.gz`
on the genome browser and read by Bio.AlignIO.

**Files here (7):**

```text
README.md                                                         9.2 KB
bigMaf.as                                                         0.3 KB
bug2453.maf                                                       1.1 KB
humor.maf                                                        33.1 KB
ucscSample.maf                                                    6.6 KB
ucscSimpleExample.maf                                             0.6 KB
ucsc_test.maf                                                     1.3 KB
```

**Where they come from:** `bug2453.maf`, `humor.maf`, `ucsc_test.maf` from [Biopython Tests/MAF](https://github.com/biopython/biopython/tree/master/Tests); `ucscSample.maf`, `ucscSimpleExample.maf`, LAST/LASTZ outputs from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** `bigMaf.as` declares the BigBed schema used to index MAFs (see `bigbed/`). Spec: [MAF format](https://genome.ucsc.edu/FAQ/FAQformat.html#format5).

## The format, block by block

A MAF file is line-oriented text. It starts with an optional UCSC `track`
line and a `##maf` metadata line, followed by comment lines starting with
`#` and then alignment blocks separated by blank lines. Each block starts
with an `a` line and contains one `s` line per sequence. This is the whole
of `ucscSimpleExample.maf`:

```text
##maf version=1 scoring=tba.v8
# tba.v8 (((human chimp) baboon) (mouse rat))
# multiz.v7
# maf_project.v5 _tba_right.maf3 mouse _tba_C
# single_cov2.v4 single_cov2 /dev/stdin

a score=23262.0
s hg16.chr7    27578828 38 + 158545518 AAA-GGGAATGTTAACCAAATGA---ATTGTCTCTTACGGTG
s panTro1.chr6 28741140 38 + 161576975 AAA-GGGAATGTTAACCAAATGA---ATTGTCTCTTACGGTG
s baboon         116834 38 +   4622798 AAA-GGGAATGTTAACCAAATGA---GTTGTCTCTTATGGTG
s mm4.chr6     53215344 38 + 151104725 -AATGGGAATGTTAAGCAAACGA---ATTGTCTCTCAGTGTG
s rn3.chr4     81344243 40 + 187371129 -AA-GGGGATGCTAAGCCAATGAGTTGTTGTCTCTCAATGTG
```

The `##maf` line carries `version=1` and an optional scoring scheme
(`scoring=tba.v8` in `ucscSimpleExample.maf`; `scoring=autoMZ.v1` in
`ucscSample.maf`). The `a` line can carry a `score=...` value; `humor.maf`
uses a bare `a` with no score. The `s` line has six space-separated fixed
fields:

| Field | Example | Meaning |
|---|---|---|
| src | `hg16.chr7` | source sequence name, often `database.chromosome` |
| start | `27578828` | 0-based start on the source sequence |
| size | `38` | number of non-gap bases in the text field |
| strand | `+` | `+` or `-`; for `-`, coordinates refer to the reverse complement |
| srcSize | `158545518` | total length of the source sequence |
| text | `AAA-GGGA...` | aligned bases and `-` gaps |

All `s` lines in a block have the same text length: 42 columns in the
example above. The `size` column counts only non-dash characters, so the
five rows have sizes 38, 38, 38, 38 and 40 while all have 42 text
characters. The first `s` line is the reference sequence for the block.

### Strand and coordinates

On a minus-strand row, `start` is the start relative to the
reverse-complemented source sequence. In `ucscSample.maf` this row is
minus-strand:

```text
s tarSyr1.scaffold_17151           3427 54 -     26561 AGGAAGCATGTATAATTCTAGCTAAAATTTGTTATAAAACACATAGGT-TTTCTT
```

Its source length is 26,561 and it covers 54 non-gap bases starting at 3,427
on the reverse-complemented sequence. In forward coordinates the interval
is `26561 - (3427 + 54) = 23080` to `26561 - 3427 = 23134`.

### Optional q, i and e lines

`ucscSample.maf` shows the optional line types defined by the MAF spec:

```text
s equCab2.chr1                155667141 55 + 185838109 AGGAAGCATGTACATTTCAGTTTAAAATTTGGCATAAAACACTCAGATTTTCTTG
q equCab2.chr1                                         9999999999999999999999999999999999999999999999999999999
i equCab2.chr1                N 0 C 0
```

- `q` gives one quality character per alignment column for the immediately
  preceding `s` row, using `-` at gap columns. Here every base has quality
  `9`; for a row that contains a gap, its `q` line has `-` at that column
  (see the `tarSyr1.scaffold_17151` row later in the block).
- `i` gives the context before and after the preceding `s` row:
  `src leftStatus leftCount rightStatus rightCount`. In
  `i equCab2.chr1 N 0 C 0`, `N` says this is the first sequence from that
  source and `C` says the sequence after the block is contiguous with it.
  Other status letters documented by UCSC are `I`, `n`, `M` and `T`.
- `e` lines appear after the last `s` row of a block and describe a
  sequence that is absent from the block, for example:

```text
e cavPor3.scaffold_32          16020862 1273 +  25641242 I
e xenTro2.scaffold_24           3995933 11859 -   4875303 I
e canFam2.chr30                39825347 3649 -  43206070 I
```

The `e` line has `src start size strand srcSize status`, with status `I`
meaning there are bases between this position and the block.

`q` and `i` lines are optional even for rows that are present: the first
block of `ucscSample.maf` has 8 `s` rows, 7 `q` rows and 7 `i` rows (the
`hg18.chr1` reference row has neither). Across the three blocks of
`ucscSample.maf` there are 28 `s` rows, 23 `q` rows, 25 `i` rows and 8 `e`
rows.

### The files here

- `ucscSimpleExample.maf`: one block with 5 species (`hg16.chr7`,
  `panTro1.chr6`, `baboon`, `mm4.chr6`, `rn3.chr4`), score 23262.0, 42
  alignment columns and four `#` comment lines.
- `ucsc_test.maf`: starts with a UCSC track line
  (`track name=euArc visibility=pack mafDot=off ...`) before `##maf`. It has
  three blocks with scores 23262.0, 5062.0 and 6636.0 and text lengths 42,
  6 and 13; the third block has only 4 `s` rows. Several rows are lowercase
  (for example `gcagctgaaaaca` and `ACAGCTGAAAATA`), and some lines carry
  trailing spaces.
- `bug2453.maf`: the same three blocks as `ucsc_test.maf` without the track
  line; it is a regression fixture and also contains mixed case and
  trailing whitespace.
- `ucscSample.maf`: starts with a `track name='hg18 Multiz' ...` line and
  `##maf version=1 scoring=autoMZ.v1`. It has 13 species in total, three
  blocks with 8, 9 and 11 `s` rows and text lengths 55, 23 and 56, and
  includes plus and minus strands (`+` on 17 rows, `-` on 11), `N` bases
  (for example `GGAANACCC`), and the `q`, `i` and `e` lines described above.
- `humor.maf`: two blocks with bare `a` lines (no score), three `s` rows
  each, and very long lines: 5,486 and 5,753 alignment columns. The species
  names are `NM_006987`, `NM_018289`, `mm3` and `rn3`; the first block has
  `NM_006987` on the `-` strand; the text mixes uppercase and lowercase
  bases. It has no `q`, `i` or `e` lines.
- `bigMaf.as`: not a MAF alignment file. It is a UCSC bigBed table schema
  named `bedMaf`, "Bed3 with MAF block", with fields `chrom` (string),
  `chromStart` (uint), `chromEnd` (uint) and `mafBlock` (lstring).

### Things a reader must cope with

- **Start coordinates are 0-based and strand-dependent.** On a `-` row the
  `start` field is relative to the reverse-complemented source sequence;
  convert with `srcSize - (start + size)` for the forward start. This
  differs from PSL, chain and net conventions.
- **Fixed-width blocks are not column-aligned files.** Fields can be
  separated by spaces or tabs, and `ucsc_test.maf` and `bug2453.maf` contain
  trailing spaces and lines consisting only of spaces. Parsing must split on
  whitespace and skip blank paragraphs, not slice by character position.
- **Row membership changes between blocks.** A block need not contain the
  same species as the previous block: `ucsc_test.maf` block 3 has 4 `s`
  rows rather than 5, and `ucscSample.maf` blocks have 8, 9 and 11 rows.
- **Optional line order.** `q` and `i` lines belong to the immediately
  preceding `s` line; `e` lines come after the `s` rows of the block. The
  presence of `q` or `i` varies per row, so a parser must not expect one
  `q` and one `i` for every `s`.
- **Case and `N` matter.** Lowercase and uppercase bases both appear and
  must be preserved; `N` is a base, not a gap. Gaps are `-` only.
- **Scores and track lines are optional or positional.** `humor.maf` has
  bare `a` lines; `ucsc_test.maf` has a `track` line before `##maf`;
  `bigMaf.as` is a schema that describes how to store a MAF block in a
  bigBed, not an alignment itself.

## Sources

- [UCSC MAF format FAQ](https://genome.ucsc.edu/FAQ/FAQformat.html#format5):
  header and paragraph structure, `a` and `s` fields, the zero-based start
  and reverse-complement coordinate rule, optional `q`, `i` and `e` lines,
  and UCSC track line options.
- [UCSC bigMaf help page](https://genome.ucsc.edu/goldenPath/help/bigMaf.html):
  bigBed-based storage of MAF blocks and the `bedMaf` schema.
- [Biopython Tests/MAF](https://github.com/biopython/biopython/tree/master/Tests):
  origin of `bug2453.maf`, `humor.maf` and `ucsc_test.maf`.
- [IGV test data](https://github.com/igvteam/igv/tree/main/test/data):
  upstream location of `ucscSample.maf` and `ucscSimpleExample.maf`.
