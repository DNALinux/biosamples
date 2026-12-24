# UCSC 2bit

.2bit is Jim Kent's nibble-packed binary genome format (2003): 4 bases per byte with
optional N masking, plus a header table for random access. It underlies UCSC's liftOver
chain data, the 'bigZips' downloads and pyfaidx/Biopython's TwoBit reader — 25% of the
storage of plain sequence with instant per-region seek.

**Files here (7):**

```text
README.md                                                         5.9 KB
foo.2bit                                                          0.2 KB
foo.2bit.fa                                                       0.2 KB
sacCer3.2bit                                                     2.90 MB
sequence.bigendian.2bit                                           0.8 KB
sequence.fa                                                       1.8 KB
sequence.littleendian.2bit                                        0.8 KB
```

**Where they come from:** Whole-genome `sacCer3.2bit` (S. cerevisiae) from [UCSC hgdownload](https://hgdownload.soe.ucsc.edu/goldenPath/sacCer3/bigZips/); toy big- and little-endian files + `sequence.fa` source from [Biopython Tests/TwoBit](https://github.com/biopython/biopython/tree/master/Tests); `foo.2bit`+`.fa` pair from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** `sequence.fa`/`foo.2bit.fa` are the FASTA twins of the 2bit files; format described in UCSC's `twobit.c` (kent source) docs.

## The format, byte by byte

2bit is a binary format with 32-bit fields stored either little-endian or big-endian; the
first four bytes give the byte order. Kent's signature is 0x1A412743, stored as
`43 27 41 1a` in the little-endian files here and `1a 41 27 43` in
`sequence.bigendian.2bit`. All four files in this folder have version 0.

The header is four 32-bit words:

| Offset | Size | Field | Value in foo.2bit |
|---|---|---|---|
| 0 | 4 | signature | 0x1A412743 |
| 4 | 4 | version | 0 |
| 8 | 4 | sequenceCount | 1 |
| 12 | 4 | reserved | 0 |

After the header comes an index entry per sequence: a one-byte name length, the name
bytes, and a 32-bit file offset (version 1 uses a 64-bit offset, according to Kent's
`twoBit.c`). The start of `foo.2bit` is:

```text
00000000: 4327 411a 0000 0000 0100 0000 0000 0000
          |         |         |         +-- reserved = 0
          |         |         +------------ sequenceCount = 1
          |         +---------------------- version = 0
          +-------------------------------- signature (LE) = 0x1A412743
00000010: 0463 6872 3119 0000 00
          |  c  h  r 1  +-- offset = 25 (0x19)
          +-------------- name length = 4, name "chr1"
```

At that offset each sequence has its own record:

| Field | Size |
|---|---|
| dnaSize | 4 bytes |
| nBlockCount | 4 bytes |
| nBlockStarts[nBlockCount] | 4 bytes each |
| nBlockSizes[nBlockCount] | 4 bytes each |
| maskBlockCount | 4 bytes |
| maskBlockStarts[maskBlockCount] | 4 bytes each |
| maskBlockSizes[maskBlockCount] | 4 bytes each |
| reserved | 4 bytes |
| packed DNA | ceil(dnaSize / 4) bytes |

For `foo.2bit`, `dnaSize` is 159 and the record begins at offset 25:

```text
00000019: 9f 00 00 00  08 00 00 00  00 00 00 00 ...
          dnaSize=159  nBlockCount=8  first N block start=0
```

The eight N blocks are starts `0, 119, 124, 132, 145, 151, 155, 158` with sizes
`47, 2, 1, 1, 3, 2, 1, 1`, which produces the N runs in `foo.2bit.fa`. The mask block
table records the lowercase runs of the FASTA: count 8, starts
`88, 121, 125, 134, 136, 140, 148, 157`, sizes `31, 2, 2, 1, 1, 5, 3, 1`. The reserved
word is 0 and the 40 packed bytes start at offset 169. Each byte holds four bases in
the order T=0, C=1, A=2, G=3, first base in the two high bits. The first packed bytes
`00 00 ... 02 44 84 ...` decode to T where an N block applies and to `ACTCTATCTAT...`
after the 47-base leading N block.

`sequence.bigendian.2bit` and `sequence.littleendian.2bit` contain the same six
sequences (`seq11111` through `seq6`), the same index offsets and the same packed
nucleotide bytes; only the 32-bit fields are byte-swapped. `sacCer3.2bit` has 17
chromosomes and no soft-masking blocks; `chrI` has dnaSize 230218 and nBlockCount 0, so
its record is 16 bytes of counts and reserved words (dnaSize, nBlockCount,
maskBlockCount, reserved) plus 57555 packed bytes.

### Things a reader must cope with

- **Endianness.** Both byte orders occur in this folder. Compare the first four bytes
  against `1a 41 27 43` (big-endian) or `43 27 41 1a` (little-endian); every 32-bit
  field in the record uses the same order.
- **Extra trailing byte.** `sequence.bigendian.2bit` is 771 bytes against 770 for the
  little-endian file. Its last sequence ends with four packed bytes `9c 9c 00 00`,
  followed by one extra `0a` byte that is not part of the record.
- **N bases are not stored as a fifth code.** Packed DNA contains T where an N block
  covers the position; the N and mask tables have to be applied on top of the decoded
  bases.
- **Masking is a separate table.** `foo.2bit` stores lowercase bases in the mask block
  table; reading only the packed DNA loses the case. `sacCer3.2bit` has nBlockCount 0
  for `chrI` and no mask blocks.
- **The index name length is one byte, not a 32-bit integer.** The sequence offset
  that follows is 4 bytes in version 0 (8 bytes in version 1).

## Sources

- [UCSC 2bit help page](https://genome.ucsc.edu/goldenPath/help/twoBit.html): the
  `faToTwoBit`, `twoBitInfo` and `twoBitToFa` tools and the `.2bit` files in bigZips.
- [Kent source `src/lib/twoBit.c`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/lib/twoBit.c)
  and [`src/inc/twoBit.h`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/inc/twoBit.h):
  the record layout including nBlock and maskBlock tables, the reserved word, the
  one-byte name length, and the version 1 64-bit index offset.
- [Kent source `src/inc/sig.h`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/inc/sig.h):
  the `twoBitSig` (0x1A412743) and `twoBitSwapSig` (0x4327411A) constants.
