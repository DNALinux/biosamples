# BigBed

BigBed indexes BED-style annotations in an on-disk B-tree, created with
`bedToBigBed` (Kent et al. 2010). The schema of the extra columns is declared in an
autoSQL (`.as`) file — several such schemas (`chromAlias`, genePred, chain, narrowPeak,
psl) are found in `as/`. Consumed directly by UCSC, IGV, and the bigBedToBed tool family.

**Files here (7):**

```text
README.md                                                         9.1 KB
bed12.bb                                                         19.5 KB
bigChain.bb                                                      19.6 KB
bigGenePred.bb                                                  134.1 KB
bigNarrowPeak.bb                                                 18.9 KB
bigbedtest.bb                                                    13.1 KB
chromAlias.bb                                                    42.8 KB
```

**Where they come from:** `bed12.bb`, `bigbedtest.bb` from [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests); `bigGenePred.bb`, `bigNarrowPeak.bb`, `bigChain.bb`, `chromAlias.bb` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** `as/` holds the autoSQL schema declarations these files rely on. Spec: [BigBed description](https://genome.ucsc.edu/goldenPath/help/bigBed.html); Kent 2010 paper.

## The format, record by record

All six bigBed files are version 4 and little-endian, with magic 0x8789F2EB
(`eb f2 89 87` on disk) repeated in the last four bytes. They share the 64-byte header
layout of bigWig, as described in Kent's `bbiFile.h`, with bigBed-specific meanings:
`fieldCount` is the number of BED columns, `definedFieldCount` is how many of those are
the standard BED columns, and `autoSqlOffset` points to a NUL-terminated autoSQL schema
string embedded in the file.

| File | fields | defined | autoSQL table | zoomLevels | uncompressBufSize |
|---|---|---|---|---|---|
| bed12.bb | 12 | 12 | bed | 2 | 16384 |
| bigbedtest.bb | 6 | 6 | bed | 1 | 16384 |
| bigChain.bb | 12 | 6 | bigChain | 0 | 16384 |
| bigGenePred.bb | 37 | 12 | bigCat | 0 | 382676 |
| bigNarrowPeak.bb | 10 | 6 | narrowPeak | 0 | 26505 |
| chromAlias.bb | 8 | 3 | chromAlias | 1 | 16384 |

The header of `bed12.bb`:

```text
00000000: ebf2 8987 0400 0200 7604 0000 0000 0000
00000010: a704 0000 0000 0000 1805 0000 0000 0000
00000020: 0c00 0c00 3001 0000 0000 0000 0e04 0000
00000030: 0000 0000 0040 0000 3604 0000 0000 0000
```

That is magic 0x8789F2EB, version 4, zoomLevels 2, chromTreeOffset 1142 (0x476),
fullDataOffset 1191 (0x4a7), fullIndexOffset 1304 (0x518), fieldCount 12,
definedFieldCount 12, autoSqlOffset 304 (0x130), totalSummaryOffset 1038 (0x40e),
uncompressBufSize 16384 (0x4000), extensionOffset 1078 (0x436).

At `autoSqlOffset` the schema text starts directly, with no length prefix, and ends at
a NUL byte. In `bed12.bb` it runs from offset 304 to 1037 and starts:

```text
table bed
"Browser Extensible Data"
   (
   string chrom;       "Reference sequence chromosome or scaffold"
   uint   chromStart;  "Start position in chromosome"
   uint   chromEnd;    "End position in chromosome"
   ...
   int blockCount;     "Number of blocks"
   int[blockCount] blockSizes; "Comma separated list of block sizes"
   int[blockCount] chromStarts; "Start positions relative to chromStart"
   )
```

`bigGenePred.bb` embeds a different schema whose table name is `bigCat`, not
`bigGenePred`, with 37 fields: the 12 BED12 columns followed by `name2`, `cdsStartStat`,
`cdsEndStat`, `exonFrames`, transcript and gene fields, several `lstring` fields, and
annotation support fields. `bigNarrowPeak.bb` embeds `table narrowPeak` with 10 fields
(BED6 plus `signalValue`, `pValue`, `qValue`, `peak`). `bigChain.bb` embeds
`table bigChain` with 12 fields and `definedFieldCount` 6, because the six additional
chain columns start at `tSize`. `chromAlias.bb` embeds `table chromAlias` with 8 fields
and `definedFieldCount` 3.

The data section starts at `fullDataOffset` with an 8-byte record count (2 in
`bed12.bb`, 8 in `bigbedtest.bb`, 905 in `bigNarrowPeak.bb`, 4 in `bigChain.bb`, 2048
in `bigGenePred.bb`, 25 in `chromAlias.bb`). As in bigWig, the following blocks are
zlib streams found through the cirTree R-tree at `fullIndexOffset`; each leaf slot has
a file offset and a size. A decompressed bigBed block is a concatenation of records,
each with this layout:

| Part | Encoding |
|---|---|
| chromId | 32-bit integer |
| chromStart | 32-bit integer |
| chromEnd | 32-bit integer |
| remaining columns | tab-separated text, `fieldCount - 3` fields |
| terminator | one NUL byte |

`bigbedtest.bb` has three blocks; the first decompresses to 66 bytes holding three
records in its 6-column `table bed` schema: chromId 0, starts/ends 10..100, 29..39 and
200..300, with text `name1\t1\t+`, `name2\t2\t-` and `name3\t3\t+`:

```text
00 00 00 00  0a 00 00 00  64 00 00 00  6e 61 6d 65 31 09 31 09 2b 00
chromId=0    start=10     end=100      "name1\t1\t+" NUL
00 00 00 00  1d 00 00 00  27 00 00 00  6e 61 6d 65 32 09 32 09 2d 00
chromId=0    start=29     end=39       "name2\t2\t-" NUL
00 00 00 00  c8 00 00 00  2c 01 00 00  6e 61 6d 65 33 09 33 09 2b 00
chromId=0    start=200    end=300      "name3\t3\t+" NUL
```

The 12-column record in `bed12.bb` shows how BED12 fields are carried as text after the
three binary coordinates:

```text
chromId=0  start=1000  end=5000  "mRNA1\t960\t+\t1200\t4900\t255,0,0\t2\t567,488,\t0,3512," NUL
```

The block sizes are controlled by `uncompressBufSize`; `bigGenePred.bb` needs 382676
bytes because its 37-column text records are much larger, while `bigNarrowPeak.bb`
uses 26505. The first `bigNarrowPeak.bb` record has chromId 27, start 5123651, end
5123951 and text `.\t1000\t.\t99.96629\t-1.00000\t4.25952\t198`.

Chromosome names are stored in the same B+ tree at `chromTreeOffset`: magic 0x78CA8C91,
a key padded to `keySize` (5 for `bed12.bb`, 23 for `bigChain.bb` and
`bigNarrowPeak.bb`, 10 for `chromAlias.bb`), and a value of chromId and chromSize. The
R-tree at `fullIndexOffset` has magic 0x2468ACE0 and leaf slots of 32 bytes, as in
bigWig.

### Things a reader must cope with

- **Schema varies per file and is embedded in the file.** Read `fieldCount`,
  `definedFieldCount` and the NUL-terminated string at `autoSqlOffset`; do not assume a
  file named `bigGenePred.bb` declares `table bigGenePred` (this one declares
  `table bigCat`). `bigbedtest.bb` has only the 6 basic BED columns; `chromAlias.bb`
  has 8 fields but only 3 are BED-standard.
- **First three columns binary, rest text.** Each record is 12 bytes of
  chromId/chromStart/chromEnd, then the remaining fields as tab-separated text ending
  in NUL. BED12's `blockSizes` and `chromStarts` are stored as comma-separated text
  such as `567,488,` and `0,3512,`, not as packed integers.
- **Record count is 64-bit.** The data section begins with an 8-byte count of records,
  not a count of blocks. `bigbedtest.bb` has 8 records in 3 blocks;
  `bigNarrowPeak.bb` has 905 records in 2 blocks; `bigGenePred.bb` has 2048 in 4 blocks.
- **Compression is optional and block-based.** `uncompressBufSize` is nonzero here, so
  every data block is a zlib stream (`78 9c`). The cirTree leaf slot gives the
  compressed offset and size; a block can hold many records and no block header
  precedes them.
- **Zoom levels differ.** `bed12.bb` has 2, `bigbedtest.bb` and `chromAlias.bb` have 1,
  and `bigChain.bb`, `bigGenePred.bb`, `bigNarrowPeak.bb` have 0. Zoom data are
  summaries (32-byte records) plus their own cirTree index.
- **Little-endian and duplicated magic.** All integers are little-endian, and all six
  version 4 files repeat `eb f2 89 87` in their last four bytes.
- **`definedFieldCount` is smaller than `fieldCount` for extended tracks.** In
  `bigChain.bb` (12/6), `bigNarrowPeak.bb` (10/6) and `chromAlias.bb` (8/3) the columns
  beyond `definedFieldCount` are custom fields declared only by the embedded autoSQL
  schema.

## Sources

- [UCSC BigBed help page](https://genome.ucsc.edu/goldenPath/help/bigBed.html):
  the format description, `bedToBigBed` and autoSQL schemas.
- [UCSC bigGenePred help page](https://genome.ucsc.edu/goldenPath/help/bigGenePred.html)
  and [UCSC bigNarrowPeak help page](https://genome.ucsc.edu/goldenPath/help/bigNarrowPeak.html):
  the named BED variants used in this folder.
- [Kent et al. (2010), BigWig and BigBed, Bioinformatics 26(17):2204](https://doi.org/10.1093/bioinformatics/btq351):
  the paper describing the indexed binary format.
- [Kent source `src/utils/bedToBigBed/bedToBigBed.c`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/utils/bedToBigBed/bedToBigBed.c):
  record serialization (chromId, start, end, remaining columns as tab-separated text
  with a NUL terminator).
- [Kent source `src/lib/bigBed.c`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/lib/bigBed.c):
  reading of the rest fields and `bigBedIntervalToRow`.
- [Kent source `src/inc/bbiFile.h`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/inc/bbiFile.h):
  the 64-byte header, zoom headers, total summary, full data section count and cirTree.
- [IGV DataTracks documentation](https://igv.org/doc/desktop/FileFormats/DataTracks/):
  bigBed, bigGenePred and bigNarrowPeak support in IGV.
