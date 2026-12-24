# BigWig

BigWig (Kent et al., 2010, Bioinformatics/Oxford; 'bigWig and bigBed: enabling
browsing of large distributed datasets') packs Wiggle/bedGraph data into an indexed binary
B-tree allowing random access and summarised display at any zoom level. Standard for RNA
and ChIP coverage in the UCSC genome browser, IGV and deepTools; produced by
`bedGraphToBigWig`/`wigToBigWig`.

**Files here (4):**

```text
ENCFF000ARZ.chr1.bw                                             149.1 KB
README.md                                                         9.1 KB
dummy_var_sample.bigwig                                         153.3 KB
test_fixedStep.bigwig                                            18.5 KB
```

**Where they come from:** `dummy_var_sample.bigwig`, `test_fixedStep.bigwig` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data); ENCODE signal file `ENCFF000ARZ.chr1.bw` also from IGV testdata.

**Reference files:** The wiggle/bedGraph sources of some of these files are in `wig/` and `bedgraph/`. Spec: [BigWig description](https://samtools.github.io/hts-specs/) and Kent 2010 paper.

## The format, block by block

All three bigWig files use version 4, little-endian integers and the magic 0x888FFC26
(`26 fc 8f 88` on disk). Version 4 files repeat the magic in the last four bytes; all
three here end with `26 fc 8f 88`. The 64-byte header is followed by zoom headers, then
the sections listed in the header.

| Offset | Size | Field | `test_fixedStep.bigwig` |
|---|---|---|---|
| 0 | 4 | magic 0x888FFC26 | `26 fc 8f 88` |
| 4 | 2 | version | 4 |
| 6 | 2 | zoomLevels | 2 |
| 8 | 8 | chromTreeOffset | 152 |
| 16 | 8 | fullDataOffset | 201 |
| 24 | 8 | fullIndexOffset | 263 |
| 32 | 2 | fieldCount | 0 |
| 34 | 2 | definedFieldCount | 0 |
| 36 | 8 | autoSqlOffset | 0 |
| 44 | 8 | totalSummaryOffset | 112 |
| 52 | 4 | uncompressBufSize | 32768 |
| 56 | 8 | extensionOffset | 0 |

```text
00000000: 26fc 8f88 0400 0200 9800 0000 0000 0000
00000010: c900 0000 0000 0000 0701 0000 0000 0000
00000020: 0000 0000 0000 0000 0000 0000 7000 0000
00000030: 0000 0000 0080 0000 0000 0000 0000 0000
```

Each zoom header is 24 bytes: `reductionLevel` (4), `reserved` (4), `dataOffset` (8),
`indexOffset` (8). `test_fixedStep.bigwig` has two zoom levels: reduction 22 at data
offset 6467 with index at 6509, and reduction 88 at data offset 12713 with index at
12755. The fourth field is an index offset, not a data size; a cirTree header with
magic 0x2468ACE0 sits at each of those offsets. `ENCFF000ARZ.chr1.bw` has 10 zoom
levels with reductions from 513 to 134479872.

### The chromosome tree and R-tree index

`chromTreeOffset` points to a B+ tree header: magic 0x78CA8C91, blockSize (4), keySize
(4), valSize (4 bytes, value 8 in all files here), itemCount (8), reserved (8), then
a root node with
`isLeaf`, `reserved` and a 16-bit count. Keys are chromosome names padded to `keySize`
bytes; the value is a chromId (4) and chrom size (4). `test_fixedStep.bigwig` has one
chromosome:

```text
00000098: 918c ca78 0100 0000 0500 0000 0800 0000
000000a8: 0100 0000 0000 0000 0000 0000 0000 0000
000000b8: 0100 0100 6368 7231 3900 0000 0097 3c86
000000c8: 03
```

This decodes as chromTree magic 0x78CA8C91, blockSize 1, keySize 5, valSize 8,
itemCount 1, leaf node with one item: key `chr19\0`, chromId 0, chromSize 59128983.

`fullIndexOffset` points to a cirTree R-tree header: magic 0x2468ACE0, blockSize,
itemCount (8), start/end chrom and base, endFileOffset, itemsPerSlot, reserved. In
`test_fixedStep.bigwig` the index has one leaf node. A leaf slot is 32 bytes:

| Field | Size | Value in the single slot |
|---|---|---|
| startChromIx | 4 | 0 |
| startBase | 4 | 5930739 |
| endChromIx | 4 | 0 |
| endBase | 4 | 5930749 |
| offset | 8 | 209 |
| size | 8 | 54 |

```text
00000137: 0100 0100 0000 0000 f37e 5a00 0000 0000
          leaf=1 count=1  startChrom=0  startBase=5930739
00000147: fd7e 5a00 d100 0000 0000 0000 3600 0000
          endBase=5930749  offset=0xd1 (209)  size=0x36 (54)
```

Offset 209 is where the only zlib stream begins and 54 is its compressed length,
ending at the index at 263.

### The data section

`fullDataOffset` points to an 8-byte section count (a 64-bit integer: 1 for
`test_fixedStep.bigwig` and `ENCFF000ARZ.chr1.bw`, 23 for `dummy_var_sample.bigwig`),
followed by zlib-compressed sections. The R-tree leaf entries give each compressed
block's offset and size, so the streams have no length or separator of their own. All
three files have `uncompressBufSize` 32768, so every section is compressed.

Decompressing the 54 bytes at offset 209 of `test_fixedStep.bigwig` gives 64 bytes: a
24-byte section header and 10 floats.

```text
00 00 00 00  chromId = 0 (chr19)
f3 7e 5a 00  chromStart = 5930739
fd 7e 5a 00  chromEnd = 5930749
01 00 00 00  itemStep = 1
01 00 00 00  itemSpan = 1
03           type = 3 (fixedStep)
00           reserved
0a 00        itemCount = 10
00 00 7a 44  floats: 1000.0, 900.0, 800.0, 700.0, 600.0, 500.0, 400.0,
             300.0, 200.0, 100.0
```

The type byte selects the item layout. Kent's `bwgInternal.h` defines 1 = bedGraph
(12 bytes per item: start, end, float value), 2 = variableStep (8 bytes: start, float),
and 3 = fixedStep (4 bytes: float), with step and span taken from the section header.
The files show all three cases: `test_fixedStep.bigwig` is fixedStep (type 3, step 1,
span 1); `dummy_var_sample.bigwig` and `ENCFF000ARZ.chr1.bw` are variableStep (type 2,
span 1 and span 25, step 0). The first block of `dummy_var_sample.bigwig` has 63 items
on chromId 0; the first block of `ENCFF000ARZ.chr1.bw` has 1024 items with start
72455650 and end 72490675.

The total summary at `totalSummaryOffset` is 40 bytes: a 64-bit basesCovered count and
four doubles (min, max, sum, sum of squares). For `test_fixedStep.bigwig` it is 10
bases, min 100, max 1000, sum 5500, sum of squares 3850000. For `ENCFF000ARZ.chr1.bw`
it is 25600 bases, min about 0.04, max about 13.6.

Zoom data blocks also start with a 32-bit item count and, when `uncompressBufSize` is
non-zero, hold a zlib stream of fixed 32-byte records: chromId, start, end, validCount,
minVal, maxVal, sumData, sumSquares (four 32-bit integers, then four floats).
Decompressing zoom level 0 data of `test_fixedStep.bigwig` (offset 6471, after the
4-byte count 1) gives one record: chromId 0, start 5930739, end 5930761, validCount 10,
min 100, max 1000, sum 5500, sumSquares 3850000.

### Things a reader must cope with

- **Little-endian throughout.** Every integer and float in these files is
  little-endian, including the 2-byte version and zoom count and the 8-byte offsets.
- **A section count that is 64 bits.** Version 2 and later store `sectionCount` as an
  8-byte integer; reading only 4 bytes shifts the first zlib stream by four bytes.
- **The R-tree leaf item is 32 bytes.** It carries four 32-bit range fields, an 8-byte
  file offset and an 8-byte size. Index nodes use a different 24-byte slot with no
  size.
- **Blocks are zlib, not gzip.** The streams start with `78 9c` and are raw zlib data;
  `uncompressBufSize` must be used as the output buffer bound (32768 here). A file
  with `uncompressBufSize` 0 stores section data uncompressed.
- **Zoom headers hold an index offset, not a size.** The fourth field of each 24-byte
  zoom header is `indexOffset`; the zoom data and its cirTree index are separate
  regions. Zoom data is a summary, not the raw sections: in `test_fixedStep.bigwig`
  zoom 0 spans 5930739 to 5930761 over 10 bases, while zoom 1 spans to 5930827.
- **Zoom level 0 data is itself compressed.** It begins with a 4-byte count followed
  by a zlib stream of 32-byte summary records.
- **Chromosome names are NUL-padded to `keySize`.** In `test_fixedStep.bigwig` keySize
  is 5; the key is `chr19\0`. The key length differs from file to file (5 in the
  bigWig files here, 23 in `bigbed/bigChain.bb`).
- **The magic is repeated at the end of the file.** All three version 4 files end with
  `26 fc 8f 88`, matching the first four bytes.

## Sources

- [UCSC bigWig help page](https://genome.ucsc.edu/goldenPath/help/bigWig.html):
  the format description and `wigToBigWig`/`bedGraphToBigWig`.
- [Kent et al. (2010), BigWig and BigBed, Bioinformatics 26(17):2204](https://doi.org/10.1093/bioinformatics/btq351):
  the paper describing the indexed binary format.
- [Kent source `src/inc/bbiFile.h`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/inc/bbiFile.h):
  header, zoom header, total summary and section layout, plus the version history
  (version 2 64-bit sectionCount, version 3 zlib compression, version 4 trailing
  signature).
- [Kent source `src/inc/bwgInternal.h`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/inc/bwgInternal.h):
  the section type codes 1 = bedGraph, 2 = variableStep, 3 = fixedStep and their disk
  item layouts.
- [Kent source `src/inc/bPlusTree.h`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/inc/bPlusTree.h)
  and [`src/lib/cirTree.c`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/lib/cirTree.c):
  the chromosome B+ tree and the R-tree leaf slot format.
- [IGV DataTracks documentation](https://igv.org/doc/desktop/FileFormats/DataTracks/)
  and [quantitative data documentation](https://igv.org/doc/desktop/UserGuide/tracks/quantitative_data/):
  bigWig use in IGV.
