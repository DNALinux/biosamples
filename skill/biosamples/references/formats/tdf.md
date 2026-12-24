# TDF

TDF (Tile Data Format) is IGV's indexed, tiled, summarised coverage format: an
igvtools-generated binary tree of window counts allowing fast zooming over huge BAM/Wig
tracks.

**Files here (2):**

```text
README.md                                                         6.7 KB
wholeGenomeTest.tdf                                              1.62 MB
```

**Where they come from:** `wholeGenomeTest.tdf` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** Format reference: IGV [igvtools TDF](https://software.broadinstitute.org/software/igv/igvtools).

## The format, section by section

`wholeGenomeTest.tdf` is version 4. Its first 24 bytes are the fixed header, followed by
1077 bytes of variable header, the data tiles, the dataset index and the group index.
The header fields are little-endian:

| Offset | Size | Field | Value in wholeGenomeTest.tdf |
|---|---|---|---|
| 0 | 4 | magic | `TDF4` |
| 4 | 4 | version | 4 |
| 8 | 8 | index position | 1688183 |
| 16 | 4 | index size in bytes | 5914 |
| 20 | 4 | header size after byte 24 | 1077 |

```text
00000000: 5444 4634 0400 0000 77c2 1900 0000 0000  TDF4....w.......
00000010: 1a17 0000 3504 0000 0100 0000 6d65 616e  ....5.......mean
00000020: 004f 5448 4552 0020 2020 2020 2020 2020  .OTHER.         
```

The 8-byte `index position` 1688183 plus the 4-byte `index size` 5914 equals the file
length 1694097, so the master index occupies the tail of the file. The variable header
starts at offset 24:

- 4-byte count of window functions, here 1, followed by the NUL-terminated name `mean`.
- NUL-terminated data type string `OTHER`.
- NUL-terminated track line, here 1023 spaces (trimmed by IGV).
- 4-byte track name count, here 1, followed by NUL-terminated
  `wholeGenomeTest.bedgraph`.
- NUL-terminated genome ID `hg18`.
- 4-byte flags, here 1. Bit 0 (`GZIP_FLAG = 0x1`) marks compressed tiles.

Offset `24 + 1077 = 1101` is where the data tiles begin; the bytes there start with
the zlib header `78 9c`.

The master index at 1688183 begins with a 4-byte count of datasets, here 226, then one
entry per dataset: NUL-terminated name, 8-byte file position and 4-byte byte size. The
first two entries are:

```text
e2 00 00 00                                      dataset count = 226 (0xe2)
/All/z0/mean 00  d4 e1 12 00 00 00 00 00  1e 00 00 00
                 position = 1237460, size = 30
/chr1/z0/mean 00 f2 e1 12 00 00 00 00 00  1e 00 00 00
                 position = 1237490, size = 30
```

Dataset names have the form `/chr/zoom/windowFunction`, with `/All/z0/mean` for the
whole-genome view and `/chr1/z0/mean` through `/chrM/raw` for chromosomes. The last
dataset is `/chrM/raw` at position 1687814, size 30. After the dataset entries the
index holds a 4-byte group count, here 1, and a group entry named `/` at position
1687844, size 339.

The root group at 1687844 is a count of key-value attributes (12 here) with
NUL-terminated strings: `Median=12.5`, `chromosomes=chr1,chr2,...,chrM`,
`98th Percentile=24.0`, `maxZoom=7`, `90th Percentile=22.0`, `Maximum=24.0`,
`Minimum=1.0`, `10th Percentile=3.0`, `2nd Percentile=1.0`,
`userPercentileAutoscaling=true`, `genome=hg18` and `Mean=9.768194`.

A dataset entry gives one or more tiles. `/chr1/z0/mean` at position 1237490 begins
with 4-byte attribute count 0, then the NUL-terminated data type `FLOAT`, a 4-byte
float `tileWidth` (247249728.0 for this whole-chromosome tile), a 4-byte `nTiles` (1),
and for each tile an 8-byte file position and 4-byte byte size. Here the single tile is
at position 66832, size 49. Its bytes begin with `78 9c`, a zlib stream, which
decompresses to a tile whose first field is the NUL-terminated type `fixedStep`:

```text
fixedStep 00  bc 02 00 00  00 00 00 00  bc 77 ac 48  ...
nPositions=700  start=0  span=float(0x48ac77bc)
```

The rest of the decompressed tile is 700 floats, one per position at this zoom level.
`wholeGenomeTest.tdf` contains 226 datasets across zoom levels 0 through 7 for `/All`
and chromosomes such as `/chr1`, ending with raw data for `/chrM`; the `maxZoom`
attribute is 7. The variable tile types in IGV are `fixedStep`, `variableStep`, `bed`
and `bedWithName`; this file uses `fixedStep`.

### Things a reader must cope with

- **Little-endian and magic `TDF4`.** The 4-byte magic also accepts `IBF` prefixes in
  IGV's reader, but this file uses `TDF4`. The header is 24 fixed bytes plus
  `headerSize` variable bytes; the master index starts at `indexPosition`, not at a
  fixed offset.
- **The index is at the end.** `indexPosition + indexSize` reaches the end of the file
  here. The 226 dataset entries and 1 group entry are names with a 64-bit position and
  32-bit size; the group entry comes after the dataset list.
- **Tiles are zlib-compressed, not gzip-wrapped.** Although the header flag is named
  `GZIP_FLAG`, the tile at position 66832 starts with `78 9c` and inflates with zlib;
  the first bytes of the decompressed tile are the NUL-terminated tile type
  `fixedStep`, followed by position count, start and span.
- **`tileWidth` is a float, not an integer.** It is read as a 4-byte float (247249728.0
  here), and the tile's `span` is also a 4-byte float; the number of floats in the
  decompressed tile is `nPositions` (700 here), and each dataset's tile list stores a
  64-bit file position plus a 32-bit byte size.
- **Zoom 0 is not necessarily raw data.** Dataset names encode both chromosome and
  zoom: `/All/z0/mean` and `/chr1/z0/mean` are summaries at zoom 0, while `/chrM/raw`
  is the raw dataset. Window functions are listed in the variable header, here only
  `mean`.
- **Attributes are a simple dictionary.** The root group `/` has 12 key-value pairs;
  the `genome` and `maxZoom` values are attributes, not header fields. Group attributes
  and dataset attributes are both prefixed by an initial 4-byte count (0 attributes on
  `/chr1/z0/mean`).

## Sources

- [IGV TDF format wiki](https://github.com/igvteam/igv/wiki/TDF-Format): header
  (magic, indexPosition, indexSize, headerSize), tiles, datasets and master index.
- [IGV `TDFReader.java`](https://github.com/igvteam/igv/blob/main/src/main/java/org/igv/tdf/TDFReader.java):
  24-byte header, variable header fields, master index, dataset and tile reading, and
  the compression flag.
- [IGV `TDFDataset.java`](https://github.com/igvteam/igv/blob/main/src/main/java/org/igv/tdf/TDFDataset.java):
  dataset attributes, data type string, float tileWidth, tile position/size list.
- [IGV `TDFFixedTile.java`](https://github.com/igvteam/igv/blob/main/src/main/java/org/igv/tdf/TDFFixedTile.java):
  tile type string, nPositions, start, span and float values.
- [IGV `igvtools` TDF documentation](https://igv.org/doc/desktop/UserGuide/tools/igvtools_ui/):
  `toTDF` conversion and supported input formats.
