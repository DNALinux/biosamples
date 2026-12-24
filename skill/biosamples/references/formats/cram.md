# CRAM

CRAM is a reference-based, column-oriented compression of alignments, developed at
the Sanger / EBI (Markus Fritz, Vadim Zalunin, Chris Saunders) with spec versions 3.0
(2014) and 3.1 (2021). Compared with BAM it shrinks alignments 2–5× further by encoding
only differences against a reference genome, and it is fully lossless or lossy by choice.
Produced and consumed by `samtools view -C`, htsjdk, and adopted by GA4GH/IGV. Indexes
(`.crai`) live beside the files here.

**Files here (6):**

```text
README.md                                                         9.5 KB
auxf.values_java.cram                                             5.0 KB
ce.5b_java.cram                                                   6.6 KB
range.cram                                                       10.9 KB
range.cram.crai                                                   0.1 KB
test_input_1_a.cram                                               3.1 KB
```

**Where they come from:** `range.cram`/`range.cram.crai` from [htslib](https://github.com/samtools/htslib/tree/develop/test); `test_input_1_a.cram` from [samtools test data](https://github.com/samtools/samtools/tree/develop/test/dat); HTSJDK-generated CRAMs (`auxf.values_java.cram`, `ce.5b_java.cram`) also from htslib tests.

**Reference files:** `range.cram.crai` is the CRAM index. Spec: [CRAM v3](https://samtools.github.io/hts-specs/CRAMv3.pdf).

## The format, container by container

A CRAM file is binary and starts with a small file definition: the four
bytes `CRAM`, a major and minor version byte, and a 20-byte file ID. All
four files here declare version 3.0 (`43 52 41 4d 03 00`). The IDs differ:
`range.cram` has `-` followed by NUL bytes, `test_input_1_a.cram` has its
file name, `ce.5b_java.cram` has `ce#5b.sam`, and `auxf.values_java.cram`
has `auxf#values.bam` padded with NULs.

The rest of the file is a series of containers. Each container has a
binary header followed by blocks. This is the start of `range.cram`:

```text
00000000: 4352 414d 0300 2d00 0000 0000 0000 0000  CRAM..-.........
00000010: 0000 0000 0000 0000 0000 ac02 0000 0000  ................
00000020: 0000 0000 0202 0081 c14c 6038 ab01 0000  .........L`8....
```

- Bytes 0 to 5: the magic `CRAM` and version 3.0.
- Bytes 6 to 25: the 20-byte file ID (`2d` is `-`, the rest NUL).
- Bytes 26 to 29: `ac 02 00 00` = 684, the total size of this container's
  blocks in bytes.
- Bytes 30 to 36: reference ID 0, starting position 0, span 0, record count
  0, record counter 0, base count 0 and block count 2.
- Byte 37: landmark count 2; landmark 0 is 0 and landmark 1 is `81 c1`,
  which decodes as 449.
- Bytes 41 to 44: container header CRC32 `4c 60 38 ab`.
- Byte 45 starts block 0: method `01` (gzip), content type `00` (file
  header), content ID 0, compressed size 438 and raw size 747.

The first container is the header container. Its gzip block expands to 747
bytes starting `e7 02 00 00`, a 32-bit little-endian length (743), followed
by the SAM header text beginning `@HD	VN:1.4	SO:coordinate`. The second
block in this container is 224 bytes of NULs. The specification allows such
zero-filled expansion blocks so a small SAM header edit can be made in place.
In `test_input_1_a.cram` the same header block is gzip-compressed and
expands to 241 bytes (4-byte length 237 plus the SAM header), followed by a
99-byte zero block. The cramtools-written `ce.5b_java.cram` and
`auxf.values_java.cram` instead store their headers uncompressed in a
1024-byte block.

### Data containers and blocks

Container 1 of `range.cram` starts at byte 729:

```text
length 4141  refid -2  start 0  span 0  nrec 50  rcount 0
bases 5000   nblocks 17  landmarks [704]  header CRC 39640d48
```

The next two containers start at bytes 4893 (50 records) and 9247 (12
records). Together they hold the 112 records also present in `range.bam`.
Container 2 has record counter 50 and container 3 has record counter 100.
The reference ID is `-2`, meaning a multi-reference container: this file has
slices whose records come from more than one of `CHROMOSOME_I` to
`CHROMOSOME_IV`. A reference ID of `-1` would mean unmapped records. For
single-reference containers, `test_input_1_a.cram` shows reference ID 0
with start 50 and 2 records, reference ID 1 with start 7 and 6 records, then
a multi-reference container with 7 records, for 15 records in all.

A block header is a method byte, a content type byte, a content ID (itf8),
a compressed size (itf8), a raw size (itf8), then the block data, then a
4-byte CRC32. Content types are 0 = file header, 1 = compression header,
2 = slice header, 4 = external data and 5 = core data. In `range.cram`
container 1, the first block at byte 752 is a raw compression header
(content type 1, 693 bytes); the slice header (content type 2, 79 bytes)
starts at the landmark offset 704 relative to the first block. The `itf8`
encoding is the variable-length integer used throughout CRAM; values such as
`-1` and `-2` use its 5-byte signed form.

### Reference dependence

CRAM encodes reads against a reference sequence. The SAM headers in
`range.cram`, `ce.5b_java.cram` and `auxf.values_java.cram` carry M5
checksums on `@SQ`, for example
`M5:8ede36131e0dbf3417807e48f77f3ebd` for `CHROMOSOME_I` in `range.cram`.
When no reference is supplied, `samtools view` tries to fetch the sequence
by MD5 (here it attempted
`https://www.ebi.ac.uk/ena/cram/md5/8ede36131e0dbf3417807e48f77f3ebd`)
and fails with `Unable to fetch reference`. The headers of
`test_input_1_a.cram` have no M5 values, and that file decodes without an
external reference. The other files need the reference or an equivalent
sequence source before their records can be decoded.

### The CRAI index

`range.cram.crai` is a gzip-compressed text file. Decompressing it gives six
tab-separated lines:

```text
0	914	1596	729	704	3437
1	1136	1819	729	704	3437
1	2976	107	4893	737	3594
2	1012	2041	4893	737	3594
3	922	504	4893	737	3594
3	1422	1163	9247	509	1327
```

The six columns are reference ID, alignment start, alignment span, container
byte offset, slice byte offset and slice size. The container offsets
729, 4893 and 9247 are the starts of the three data containers above, and
the slice offsets 704, 737 and 509 match their landmark values. Multi-
reference slices produce one index line per reference they cover, which is
why there are six lines for three data containers.

### The files here

- `range.cram`: 112 records in three data containers; header has `@HD`,
  one `@RG` and seven `@SQ` lines for `CHROMOSOME_I` to `CHROMOSOME_MtDNA`;
  the data are on the first four chromosomes, matching `bam/range.bam`.
  The file ends with two identical 38-byte EOF containers, each with
  length 15, reference ID -1 and start 4542278 (the value `0x454f46`, which
  is ASCII `EOF`).
- `test_input_1_a.cram`: 15 records, same read set as
  `bam/test_input_1_a.bam`. One difference is the unmapped read `u1`: the
  BAM has CIGAR `23M` and MAPQ 30, while the CRAM has CIGAR `*` and MAPQ 0.
- `ce.5b_java.cram`: 7 records across five references `CHROMOSOME_I` to
  `CHROMOSOME_V`, written by cramtools 3.0-b39 with `-Q` and
  `--capture-all-tags`; header has `@HD VN:1.4`.
- `auxf.values_java.cram`: 2 records on one 20-base reference named
  `Sheila` (`@SQ SN:Sheila LN:20 M5:7ddd8a4b4f2c1dec43476a738b1a9b72`),
  written by cramtools 3.0-b202 with `@HD VN:1.5 SO:unsorted`.

### Things a reader must cope with

- **Binary containers, not lines.** A reader must parse container headers,
  `itf8` integers, block headers, compressed sizes, raw sizes and CRC32
  values before any SAM-like record is visible.
- **The reference can be required.** Files with M5 checksums cannot be
  decoded from the CRAM alone; `samtools view` needs `--reference`/`-T`, a
  cached reference or a network lookup. The ENA lookup used by samtools can
  fail offline. `test_input_1_a.cram` is the exception here because it has
  no M5 fields.
- **Multi-reference slices exist.** Reference ID `-2` in older readers or
  CRAM 2 files is not valid; in CRAM 3.0 it marks a slice containing more
  than one reference. `range.cram` uses it, and its CRAI needs several lines
  per slice.
- **EOF containers are structured.** The 38-byte EOF container is not a
  text marker; its `start` field is 4542278 (`0x454f46`) and its ref ID is
  -1. `range.cram` contains two of them, both at the end.
- **Container length excludes the header.** The length field counts only
  the blocks (including block headers and CRCs) that follow the container
  header. Landmarks are byte offsets from the end of the container header,
  and blocks themselves carry a trailing CRC32 in addition to the container
  header CRC32.
- **Same reads, different encodings.** `ce.5b_java.cram` and
  `auxf.values_java.cram` come from cramtools, while the others come from
  htslib; both are version 3.0, but header storage and tag ordering differ.

## Sources

- [CRAM format specification, CRAMv3.pdf](https://samtools.github.io/hts-specs/CRAMv3.pdf):
  file definition, container header structure, block headers and content
  types, header block layout, reference M5 requirements and the EOF
  container marker.
- [htslib CRAM specification source, CRAMv3.tex](https://github.com/samtools/hts-specs/blob/master/CRAMv3.tex):
  the exact wording on `itf8` signed forms, landmarks, expansion blocks and
  multi-reference containers.
- [samtools documentation](https://www.htslib.org/doc/samtools.html):
  `samtools view`, reference handling with `-T`/`--reference`, and CRAM
  indexing with `samtools index`.
- [htslib test data](https://github.com/samtools/htslib/tree/develop/test):
  origin of `range.cram`, `range.cram.crai`, `ce.5b_java.cram` and
  `auxf.values_java.cram`.
