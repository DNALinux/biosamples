# BGZF

BGZF (Blocked GNU Zip Format, part of the 2009 hts-specs) is gzip composed of 64 KB
blocks carrying extra `BC` fields, enabling indexed random access for BAM/BCF/tabix files.
`.gzi` files sit next to the compressed data and index the block offsets.

**Files here (3):**

```text
README.md                                                         5.7 KB
bgziptest.txt.gz                                                  0.2 KB
bgziptest.txt.gz.gzi                                              0.1 KB
```

**Where they come from:** `bgziptest.txt.gz` + `bgziptest.txt.gz.gzi` from [htslib](https://github.com/samtools/htslib/tree/develop/test).

**Reference files:** `bgziptest.txt.gz.gzi` is the companion index for `bgziptest.txt.gz`. Spec: [hts-specs BGZF section](https://samtools.github.io/hts-specs/SAMv1.pdf) appendix.

## The format, block by block

BGZF is a sequence of independent gzip members, each with the gzip FEXTRA flag set and
a subfield named `BC` whose payload is a 16-bit little-endian `BSIZE`, the total size of
that member minus one. The first member of `bgziptest.txt.gz` is 29 bytes:

```text
00000000: 1f8b 0804 0000 0000 00ff 0600 4243 0200
00000010: 1c00 3304 00b7 efdc 8301 0000 00
```

| Bytes | Field | Value |
|---|---|---|
| `1f 8b` | gzip ID1, ID2 | 31, 139 |
| `08` | compression method | deflate |
| `04` | flags | FEXTRA |
| `00 00 00 00` | MTIME | 0 |
| `00` | XFL | 0 |
| `ff` | OS | 255 (unknown) |
| `06 00` | XLEN | 6 |
| `42 43` | SI1, SI2 | `BC` |
| `02 00` | SLEN | 2 |
| `1c 00` | BSIZE | 28, so the member is 29 bytes |
| `33 04 00` | CDATA | raw deflate data for the one byte `1` |
| `b7 ef dc 83` | CRC32 | of `1` |
| `01 00 00 00` | ISIZE | 1 |

The whole file is six 29 to 32 byte members, with no member approaching the 64 KiB
limit:

| Member | File offset | Total bytes | BSIZE | ISIZE | Decompressed |
|---|---|---|---|---|---|
| 1 | 0 | 29 | 28 | 1 | `1` |
| 2 | 29 | 30 | 29 | 2 | `22` |
| 3 | 59 | 31 | 30 | 3 | `333` |
| 4 | 90 | 32 | 31 | 4 | `4444` |
| 5 | 122 | 31 | 30 | 5 | `55555` |
| 6 | 153 | 28 | 27 | 0 | empty |

Decompressing the concatenated payloads gives the 15-byte string `122333444455555`.
Member 6 is the standard empty BGZF terminator (28 bytes, with the empty deflate stream
`03 00`, CRC 0 and ISIZE 0):

```text
00000099: 1f8b 0804 0000 0000 00ff 0600 4243 0200
000000a9: 1b00 0300 0000 0000 0000 0000
```

Each member's deflate payload is raw (no zlib wrapper), because the gzip container
supplies the wrapper. The member boundary is not discoverable from the deflate stream
or the CRC; it comes from reading the 16-bit BSIZE in each `BC` extra field and
skipping `BSIZE + 1` bytes. The hts-specs table limits each member to 65536 bytes
uncompressed and compressed, which is why the `ISIZE` uint32 holds at most 65536 in
BGZF.

The companion `bgziptest.txt.gz.gzi` is 88 bytes, or 11 little-endian 64-bit integers:

```text
05 00 00 00 00 00 00 00
1d 00 00 00 00 00 00 00   01 00 00 00 00 00 00 00
3b 00 00 00 00 00 00 00   03 00 00 00 00 00 00 00
5a 00 00 00 00 00 00 00   06 00 00 00 00 00 00 00
7a 00 00 00 00 00 00 00   0a 00 00 00 00 00 00 00
99 00 00 00 00 00 00 00   0f 00 00 00 00 00 00 00
```

The first integer is 5, the number of offset pairs that follow; htslib's
`bgzf_index_dump` writes `noffs - 1` here and its loader allocates `x + 1` entries with
the first implicitly set to (0, 0). The five pairs are (compressed file offset,
uncompressed offset): (29, 1), (59, 3), (90, 6), (122, 10) and (153, 15). They mark the
start of members 2 through 6; the last pair points at the empty EOF member whose
uncompressed offset is 15.

### Things a reader must cope with

- **Valid gzip at the top level.** A BGZF file can be given to ordinary `gzip`/`zlib`
  gzip readers because it is concatenated gzip; decompressing `bgziptest.txt.gz` with
  gzip yields the same `122333444455555`. What plain gzip cannot do is random seek by
  block.
- **Block size is in BSIZE, not ISIZE.** The 16-bit `BSIZE` in the `BC` subfield is
  the total member size minus one; the 32-bit `ISIZE` near the end is only the
  uncompressed payload length. The first member here has BSIZE 28 and ISIZE 1.
- **Empty terminator block.** The file ends with a 28-byte member whose ISIZE is 0 and
  whose deflate payload is `03 00`. A reader must tolerate (or require) this final
  empty block; it still occupies a slot in the `.gzi` pairs here.
- **Raw deflate inside the member.** The compressed data is RFC 1951 deflate without
  the 2-byte zlib header (`78 9c` is absent; the first compressed bytes are `33 04 00`).
  Inflating it with a zlib wrapper fails.
- **The `.gzi` index omits the initial (0, 0) pair.** The count is 5 for 6 blocks; the
  reader prepends the implicit first block offset. The two values in each pair come in
  order: compressed offset first, uncompressed offset second.
- **Small blocks are legal.** This test file uses blocks decompressing to 1, 2, 3, 4
  and 5 bytes, far below the 64 KiB maximum; block boundaries do not align with lines
  or records.

## Sources

- [SAM/BAM and BGZF specification, SAMv1.pdf](https://samtools.github.io/hts-specs/SAMv1.pdf),
  subsection "The BGZF compression format" and "Random access": the gzip header
  layout, the BC subfield with BSIZE, the 64 KiB limits and virtual file offsets. The
  LaTeX source is [SAMv1.tex](https://github.com/samtools/hts-specs/blob/master/SAMv1.tex).
- [htslib `bgzf.c`](https://github.com/samtools/htslib/blob/develop/bgzf.c):
  `bgzf_index_dump_hfile` and `bgzf_index_load_hfile` show the `.gzi` layout (a 64-bit
  entry count followed by compressed/uncompressed offset pairs, with the first (0, 0)
  implied).
- [htslib test directory](https://github.com/samtools/htslib/tree/develop/test):
  source of `bgziptest.txt.gz` and its `.gzi` index.
