# AXT

AXT (alignment eXTenTion?) stores pairwise, gap-containing alignments — one record
per alignment block with its quality score ('match/mismatch summary', from the 2002-2003
BLASTZ/chimp pipeline of Webb Miller's group). Consumed by `axtChain`/`axtToMaf` and the
browser's comparative tracks.

**Files here (2):**

```text
README.md                                                         6.1 KB
chr1_GL456213_random.mm10.rn5.net.axt.gz                         20.2 KB
```

**Where they come from:** `chr1_GL456213_random.mm10.rn5.net.axt.gz` from [UCSC hgdownload](https://hgdownload.soe.ucsc.edu/goldenPath/mm10/vsRn5/axtNet/) — one of the small per-scaffold AXTs of the mouse-rat alignment.

**Reference files:** Chain/net equivalents are in `chain/` and `net/`. Spec: [AXT format](https://genome.ucsc.edu/goldenPath/help/axt.html).

## The format, block by block

`chr1_GL456213_random.mm10.rn5.net.axt.gz` is plain gzip (not BGZF). It
starts with six metadata comment lines, then 30 alignment blocks separated
by blank lines. The comment lines are:

```text
##aligner=blastz H=2000
##blastzParms=O=400,E=30
##gapPenalties=axtChain O=400 E=30
##gapPenalties=blastz O=400 E=30
##matrix=axtChain 16 100,-139,-54,-170,-139,95,-83,-54,-54,-83,95,-139,-170,-54,-139,100
##matrix=blastz 16 91,-114,-31,-123,-114,100,-125,-31,-31,-125,100,-114,-123,-31,-114,91
```

Each alignment block has three lines: one summary line and two sequence
lines. This is block 18, the shortest block in the file:

```text
18 chr1_GL456213_random 23041 23173 chr1 284702310 284702458 + 7407
CCTTCAGACTTGGTCTTCACACATATCTATTTATCATAATGAATCAATGAACATTCATTCTGTTTTCAAAACTGGAATATCCATTTAGATCCCACACGTGAAGCCATGCTGCGTATT------------------AACTATTTTTATACAT
GCTGCTAACATGGTCTTCAAA--TATCCATTCATCATAATGAATCAATGAACATTCATTCTGCTTTCAAGACTGGAATATTTATTTAGATCACACACGTGAAAACATCCTGTGtattttatacatttttttaaaaaaaaagttttatacat
```

The summary line has 9 fields:

| Field | Value | Meaning |
|---|---|---|
| 1 | `18` | alignment number, starting at 0 |
| 2 | `chr1_GL456213_random` | primary organism chromosome (target) |
| 3 | `23041` | target start, 1-based |
| 4 | `23173` | target end, inclusive |
| 5 | `chr1` | aligning organism chromosome (query) |
| 6 | `284702310` | query start |
| 7 | `284702458` | query end, inclusive |
| 8 | `+` | strand of the aligning organism |
| 9 | `7407` | blastz score |

Target coordinates are 1-based and include both endpoints: block 18 covers
`23173 - 23041 + 1 = 133` target bases, and its first sequence line has 133
non-gap characters and 18 gap characters `-`, for 151 columns. The query
spans `284702458 - 284702310 + 1 = 149` bases, and the second sequence line
has 149 non-gap characters and 2 gaps, also 151 columns. The two sequence
lines always have the same length in a block. The first sequence line is
the primary (target) sequence and the second is the aligning (query)
sequence.

Lowercase letters are soft-masked repeats and must be preserved; block 18
has 38 lowercase characters at the end of the query line
(`tattttatacatttttttaaaaaaaaagttttatacat`). The summary line's strand
field applies to the aligning organism; when it is `-`, the aligning
organism's start and end are relative to its reverse-complemented
chromosome. All 30 blocks in this file are `+`.

### The file here

- 30 blocks numbered 0 to 29, separated by blank lines (the file ends with a
  blank line as well).
- Target: every block targets `chr1_GL456213_random`, a mouse mm10 scaffold.
- Query: 28 blocks align to rat rn5 `chr1`, one (block 25) to `chr2`, and
  one (block 26) to `chr3`. Both block 25 (query `chr2`) and block 26
  (query `chr3`) are still against the same mouse scaffold.
- Blastz scores range from 3,544 (block 26) to 195,165 (block 5). Block 0
  has score 24,836 and covers target bases 2 to 386 (385 bases) and query
  bases 284,677,082 to 284,677,528 (447 bases), with 451 alignment columns
  including gaps.

### Things a reader must cope with

- **Coordinates are 1-based and inclusive.** AXT is the exception among the
  UCSC formats here: PSL, chain, net and MAF starts are 0-based, and BAM
  positions are 0-based, while AXT start and end both count the first base
  as 1 and include the end base. Use `end - start + 1` for span, and the
  non-gap sequence length equals that span.
- **Strand applies to the second (aligning) sequence.** If the strand field
  is `-`, the query start and end are on the reverse-complemented query
  chromosome, as the UCSC AXT page states. All blocks in this file are `+`,
  but a general parser must handle `-`.
- **Two sequence lines per block.** The first is the primary organism
  (target) and the second is the aligning organism (query). They have the
  same length including `-` gaps, and non-gap counts equal the inclusive
  coordinate spans.
- **Lowercase is data.** Soft-masked repeated bases appear in lowercase,
  sometimes adjacent to uppercase within one line (as at the end of block
  18). Do not uppercase sequences and expect byte identity with the file.
- **Blank lines and comments are structural.** Lines starting with `#`
  (including the six `##` metadata lines) are not blocks, and blocks are
  separated by blank lines. Do not assume every non-comment line belongs to
  a three-line record without checking for blanks.
- **Gzip, not BGZF, and no index.** The file is a single gzip stream, not a
  BGZF-indexed file. A consumer must decompress it sequentially and does not
  have random access by coordinate.

## Sources

- [UCSC AXT format](https://genome.ucsc.edu/goldenPath/help/axt.html):
  the nine summary fields, the 1-based inclusive coordinates, the strand
  rule for the aligning organism, the two sequence lines per block, blank
  line separation and lowercase repeats.
- [UCSC hgdownload mm10 vsRn5 axtNet](https://hgdownload.soe.ucsc.edu/goldenPath/mm10/vsRn5/axtNet/):
  upstream directory for `chr1_GL456213_random.mm10.rn5.net.axt.gz` and
  the source of the mm10/rat alignment.
- [UCSC chain format](https://genome.ucsc.edu/goldenPath/help/chain.html)
  and [UCSC net format](https://genome.ucsc.edu/goldenPath/help/net.html):
  the formats from which AXT files are produced by `axtChain` and
  `netToAxt`, and the coordinate conventions to compare against AXT.
