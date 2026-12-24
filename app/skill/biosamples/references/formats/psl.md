# PSL / PSLX

PSL (Pattern Space Layout) is the output format of Jim Kent's BLAT and of the UCSC
pairwise alignment pipeline: 21 tabular fields including block sizes and starting offsets
in the query and target ('psLayout format', 2002). Its PSLX extension appends the aligned
query/target sequence blocks. Used by BLAT/pslCheck, cross-chain pipelines, and the
`bigPsl` track type.

**Files here (5):**

```text
README.md                                                         7.7 KB
dna_rna.psl                                                       1.0 KB
mirna.pslx                                                        0.8 KB
psl_34_001.psl                                                    2.4 KB
pslx_34_002.pslx                                                  0.4 KB
```

**Where they come from:** `psl_34_001.psl`, `dna_rna.psl`, PSLX variants from [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** A bigPsl binary version of this schema is in `bigbed/psl_34_001.psl.bb`-style files… formal layout: UCSC [BLAT spec](https://genome.ucsc.edu/goldenPath/help/blatSpec.html) and `psLayout` documentation.

## The format, 21 columns plus 2

A PSL file starts with a fixed text header and then tab-separated alignment
lines with 21 columns. PSLX files append two more columns, the query and
target sequences for each block. This is the header and first two records of
`dna_rna.psl`:

```text
psLayout version 3

match	mis- 	rep. 	N's	Q gap	Q gap	T gap	T gap	strand	Q        	Q   	Q    	Q  	T        	T   	T    	T  	block	blockSizes 	qStarts	 tStarts
     	match	match	   	count	bases	count	bases	      	name     	size	start	end	name     	size	start	end	count
---------------------------------------------------------------------------------------------------------------------------------------------------------------
175	0	6	0	0	0	2	1530	-	NR_046654.1	181	0	181	chr3	198295559	42530895	42532606	3	63,75,43,	0,63,138,	42530895,42532020,42532563,
172	1	6	0	1	3	3	1532	-	NR_046654.1_modified	190	3	185	chr3	198295559	42530895	42532606	5	27,36,17,56,43,	5,35,71,88,144,	42530895,42530922,42532020,42532039,42532563,
```

| Col | Name | First record | Second record |
|---|---|---|---|
| 1 | matches | `175` | `172` |
| 2 | misMatches | `0` | `1` |
| 3 | repMatches | `6` | `6` |
| 4 | nCount | `0` | `0` |
| 5 | qNumInsert | `0` | `1` |
| 6 | qBaseInsert | `0` | `3` |
| 7 | tNumInsert | `2` | `3` |
| 8 | tBaseInsert | `1530` | `1532` |
| 9 | strand | `-` | `-` |
| 10 | qName | `NR_046654.1` | `NR_046654.1_modified` |
| 11 | qSize | `181` | `190` |
| 12 | qStart | `0` | `3` |
| 13 | qEnd | `181` | `185` |
| 14 | tName | `chr3` | `chr3` |
| 15 | tSize | `198295559` | `198295559` |
| 16 | tStart | `42530895` | `42530895` |
| 17 | tEnd | `42532606` | `42532606` |
| 18 | blockCount | `3` | `5` |
| 19 | blockSizes | `63,75,43,` | `27,36,17,56,43,` |
| 20 | qStarts | `0,63,138,` | `5,35,71,88,144,` |
| 21 | tStarts | `42530895,42532020,42532563,` | `42530895,42530922,42532020,42532039,42532563,` |

The coordinates are 0-based half-open. In the first record the blocks total
`63 + 75 + 43 = 181` bases, equal to `qEnd - qStart`; the target has two
gaps of 1,062 and 468 bases (`tBaseInsert = 1,530`), and its span is
`181 + 1,530 = 1,711`, equal to `42532606 - 42530895`. In the second record
the blocks total `27 + 36 + 17 + 56 + 43 = 179` bases; the query has one gap
of 3 bases, so its span is `179 + 3 = 182 = 185 - 3`, and the target has
three gaps totalling 1,532 bases, giving the same 1,711-base target span.
Here `matches + misMatches + repMatches` equals the block total in both
records (175 + 0 + 6 = 181; 172 + 1 + 6 = 179).

### Lists and PSLX columns

`blockSizes`, `qStarts` and `tStarts` are comma-separated lists with a
trailing comma and exactly `blockCount` entries. In PSLX, columns 22 and 23
are `qSeq` and `tSeq`. The first record of `mirna.pslx` has 23 columns:

```text
15	0	0	0	0	0	0	0	-	blat_1	87	41	56	chr9	141213431	38245112	38245127	1	15,	31,	38245112,	cctgaacagggtaaa,	cctgaacagggtaaa,
```

The sequence fields are also comma-terminated lists, one sequence per
block; here the single 15-base block has `qSeq` and `tSeq` both
`cctgaacagggtaaa` in lowercase. A two-block record in `mirna.pslx` has
`qSeq` `tatagt,ctcctgaacagggtaa,` and `blockSizes` `6,16,`, whose lengths
match the two blocks.

### The minus-strand coordinate rule

PSL treats the two strands differently. `qStart` and `qEnd` are always
forward-strand coordinates, but `qStarts` gives block starts relative to the
reverse-complemented query when the strand is `-`. In the `mirna.pslx`
record above, `qSize` is 87, `qStart` is 41 and `qEnd` is 56, while the
single `qStarts` entry is 31 and the block size is 15. The conversion is:

```text
qSize - qEnd   = 87 - 56 = 31   (reverse-strand block start)
qSize - qStart = 87 - 41 = 46   (reverse-strand block end)
```

So the forward interval is 41 to 56 and the reverse-complement interval is
31 to 46. `tStarts` and `tStart`/`tEnd` are always forward-strand target
coordinates.

### The files here

- `dna_rna.psl`: 4 records on 21 columns, the PSL counterparts of
  `chain/dna_rna.chain`. The query names are `NR_046654.1`,
  `NR_046654.1_modified`, `NR_111921.1` and `NR_111921.1_modified`; all
  target `chr3`. The first two are minus-strand and the last two are plus-
  strand. Block counts are 3, 5, 3 and 5.
- `psl_34_001.psl`: 22 records on 21 columns with queries `hg18_dna` and
  `hg19_dna` and targets on chromosomes 1 to 22. Block counts are 1 or 2,
  both strands occur, and `tBaseInsert` reaches 134 and `qBaseInsert` 10.
  All `nCount` values are 0 in this file.
- `mirna.pslx`: 3 records on 23 columns (including `qSeq` and `tSeq`), all
  named `blat_1`, all on the `-` strand, targeting `chr9` and `chr11`.
- `pslx_34_002.pslx`: the five-line PSL header only, with no alignment
  lines (427 bytes).

### Things a reader must cope with

- **Coordinates are 0-based half-open.** PSL `qStart`/`qEnd` and
  `tStart`/`tEnd` behave like BED intervals; SAM and AXT use 1-based
  coordinates.
- **Minus-strand `qStarts` are reversed.** `qStart` and `qEnd` are forward
  coordinates while `qStarts` is in reverse-complement coordinates. The
  formula `qSize - qEnd` and `qSize - qStart` converts between them; a
  parser that treats all three query fields alike will misplace blocks.
- **Lists end with a comma.** `blockSizes`, `qStarts`, `tStarts`, `qSeq`
  and `tSeq` have trailing commas, so splitting on commas leaves an empty
  final element. The number of entries must equal `blockCount`.
- **Header lines must be skipped.** The first five lines are a `psLayout`
  version line, a blank line, two column-description lines and a dashed
  separator. `pslx_34_002.pslx` contains only that header, and `-noHead`
  output can omit it entirely.
- **Block arithmetic is not just qEnd - qStart.** The block sizes count
  aligned bases; `qBaseInsert` and `tBaseInsert` add the gap bases between
  blocks to obtain the query and target spans.
- **PSLX adds sequence columns.** PSL files have 21 columns and PSLX files
  have 23. The appended `qSeq`/`tSeq` fields are per-block sequence lists,
  not a single concatenated sequence, and sequences can be lowercase.

## Sources

- [UCSC PSL format FAQ](https://genome.ucsc.edu/FAQ/FAQformat.html#format6):
  the 21 PSL fields, the special handling of `qStart`/`qEnd` versus
  `qStarts` on the negative strand, and the coordinate rules.
- [UCSC BLAT specification](https://genome.ucsc.edu/goldenPath/help/blatSpec.html):
  BLAT output modes, `psl` and `pslx` (`-out=pslx` adds sequences), and
  `-noHead`.
- [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests):
  upstream location of `dna_rna.psl`, `psl_34_001.psl`, `mirna.pslx` and
  `pslx_34_002.pslx`.
