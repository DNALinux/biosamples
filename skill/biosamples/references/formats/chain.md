# Chain

A UCSC chain file stores a series of colinear alignment blocks with gaps allowed,
linking two assemblies — the format created by `axtChain` and consumed by `liftOver`,
`CrossMap`, `pyliftover` and the browser's 'convert' machinery. Here you find short
human/platypus/rhesus lift chains.

**Files here (4):**

```text
README.md                                                         5.8 KB
calJac3ToCalJac4.chain                                            0.1 KB
dna_rna.chain                                                     0.4 KB
hg19ToHg38.chain                                                  0.1 KB
```

**Where they come from:** `calJac3ToCalJac4.chain`, `hg19ToHg38.chain` etc. from [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** Spec: [chain format](https://genome.ucsc.edu/goldenPath/help/chain.html) on the UCSC genome site; companion NET files in `net/`.

## The format, chain by chain

A chain file contains one or more chains separated by blank lines. Each
chain has a header line with 11 space-separated fields, followed by
tab-separated alignment block lines. The header is:

```text
chain score tName tSize tStrand tStart tEnd qName qSize qStrand qStart qEnd id
```

All coordinates are 0-based half-open intervals. These are the first two
chains of `dna_rna.chain`:

```text
chain 176 chr3 198295559 + 42530895 42532606 NR_046654.1 181 - 0 181 1
63	1062	0
75	468	0
43

chain 170 chr3 198295559 + 42530895 42532606 NR_046654.1_modified 190 - 5 187 2
27	0	3
36	1062	0
17	2	0
56	468	0
43
```

The target is `chr3` (length 198,295,559, plus strand, 42,530,895 to
42,532,606) and the query is the RNA sequence. The first chain has three
aligned blocks of sizes 63, 75 and 43, separated by target gaps `dt` of
1,062 and 468 and query gaps `dq` of 0 and 0. The last block line has only a
size, with no gap after it. Arithmetic for the first chain:

- aligned bases = 63 + 75 + 43 = 181, equal to qEnd - qStart (181 - 0);
- target gaps = 1,062 + 468 = 1,530;
- target span = 181 + 1,530 = 1,711, equal to 42,532,606 - 42,530,895.

The second chain has blocks 27, 36, 17, 56 and 43 (179 aligned bases),
target gaps 0 + 1,062 + 2 + 468 = 1,532, and query gap 3. Its target span is
179 + 1,532 = 1,711 and its query span on the `-` strand is 179 + 3 = 182,
equal to 187 - 5. The other two chains in `dna_rna.chain` are
`NR_111921.1` (chain id 3, score 182, query strand `+`, qStart 0, qEnd 204)
and `NR_111921.1_modified` (id 4, score 175, qStart 3, qEnd 208).

### Minus-strand query coordinates

When `qStrand` is `-`, `qStart` and `qEnd` are coordinates on the reverse
strand and must be converted to forward-strand coordinates with:

```text
qStartForward = qSize - qEnd
qEndForward   = qSize - qStart
```

The second chain above has qSize 190, qStart 5 and qEnd 187, so its forward
interval is 190 - 187 = 3 to 190 - 5 = 185. That is exactly `qStart 3,
qEnd 185` for the same alignment in `psl/dna_rna.psl`. The chain target
coordinates (42,530,895 to 42,530,606) also match the PSL target coordinates.
The chain score (176) is not the PSL match count (175); each format uses its
own scoring quantity.

### The other chain files

`hg19ToHg38.chain` is a single chain:

```text
chain 186177543 chr1 249250621 + 155184381 157137496 chr1 248956422 + 155214590 157167705 2
1169966	1	0
774149	0	1
8999
```

The three blocks hold 1,169,966 + 774,149 + 8,999 = 1,953,114 aligned bases,
with one target gap base and one query gap base; both spans are 1,953,115
(157,137,496 - 155,184,381 and 157,167,705 - 155,214,590).

`calJac3ToCalJac4.chain` is also a single chain:

```text
chain 806234 chr18 47448759 + 9786631 9795737 chr18 47031477 + 9754833 9763597 23
1310	567	228
6554	3	0
672
```

Its blocks total 1,310 + 6,554 + 672 = 8,536 bases; target gaps add
567 + 3 = 570 (target span 9,106) and query gaps add 228 (query span
8,764).

### Things a reader must cope with

- **0-based half-open coordinates.** The target span is tEnd - tStart and
  the query span is qEnd - qStart; SAM and AXT use 1-based coordinates.
- **Minus-strand query coordinates point the other way.** For `qStrand -`
  you must subtract qStart and qEnd from qSize to get forward coordinates.
  This is the convention that makes `chain 170` (qStart 5, qEnd 187,
  qSize 190) correspond to PSL qStart 3, qEnd 185.
- **Each block line is a size plus two gaps.** `size dt dq` means an aligned
  block of `size` bases, then a gap of `dt` bases in the target and `dq`
  bases in the query before the next block. The final line has only `size`.
  Gaps are not aligned bases; total span is the sum of sizes plus the
  relevant gaps.
- **Blank lines separate chains.** `dna_rna.chain` contains four chains;
  `hg19ToHg38.chain` and `calJac3ToCalJac4.chain` contain one each. The
  `id` field is the chain identifier.
- **Header and block separators differ.** The header fields are separated
  by spaces while the block lines use tabs (for example `63\t1062\t0`).
  Splitting the header on tabs, or block lines on runs of spaces, fails.
- **Scores are not base counts.** Chain score comes from the axtChain
  scoring scheme and can be much larger than the aligned length; it is not
  the number of matching bases and is not comparable to a PSL match column.

## Sources

- [UCSC chain format](https://genome.ucsc.edu/goldenPath/help/chain.html):
  the 11 header fields, zero-based half-open coordinates, the `qSize - qEnd`
  conversion for minus-strand queries and the block line format.
- [UCSC wiki: Chains Nets](https://genomewiki.ucsc.edu/index.php/Chains_Nets):
  background on chain construction and the minus-strand coordinate rule.
- [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests):
  upstream location of the three chain files.
- [UCSC BLAT specification](https://genome.ucsc.edu/goldenPath/help/blatSpec.html):
  background on the PSL-to-chain relationship for `dna_rna.psl`.
