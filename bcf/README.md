# BCF2

BCF (Variant Call Format's binary counterpart, version 2) stores the same
information as VCF but in a compact BGZF-based binary stream with dictionary-encoded
INFO/FORMAT keys. It is what `bcftools view -Ob` produces for large-scale variant work:
faster parsing, smaller files, indexable with `.csi`. Introduced with bcftools 1.x (2014)
after the failed BCF1 experiment; htsjdk also reads/writes it.

**Files here (7):**

```text
BCFVersion22Uncompressed.bcf                                      1.6 KB
README.md                                                         8.5 KB
VcfThatLacksAnIndex.bcf                                           7.3 KB
ex2.bgzf.bcf.csi                                                  0.1 KB
index.bcf.csi                                                     0.1 KB
serialization_test.bcf                                            7.3 KB
serialization_test.bcf.idx                                        1.1 KB
```

**Where they come from:** `BCFVersion22Uncompressed.bcf`, `VcfThatLacksAnIndex.bcf`, `serialization_test.bcf` and its `.idx` from [htsjdk variant tests](https://github.com/samtools/htsjdk/tree/master/src/test/resources/htsjdk/variant); `ex2.bgzf.bcf.csi` (spec-example index) same repo; `index.bcf.csi` from [htslib](https://github.com/samtools/htslib/tree/develop/test).

**Reference files:** `index.bcf.csi` and `ex2.bgzf.bcf.csi` are the BCF coordinate indexes. Spec: [BCF v2](https://samtools.github.io/hts-specs/VCFv4.4.pdf#bcf).

## The format, byte by byte

A BCF file has a header and then binary records. The header starts with the
three bytes `BCF`, a major version byte and a minor version byte, then a
32-bit little-endian `l_text` giving the length of the VCF header text
including its terminating NUL, then that text. These are the first bytes of
`BCFVersion22Uncompressed.bcf`:

```text
00000000: 4243 4602 023a 0200 0023 2366 696c 6566  BCF..:...##filef
00000010: 6f72 6d61 743d 5643 4676 342e 310a 2323  ormat=VCFv4.1.##
```

- `42 43 46` is the magic `BCF`.
- `02 02` is magic version 2.2 (`BCFVersion22Uncompressed.bcf`).
- `3a 02 00 00` is `l_text = 0x23a = 570`.
- Byte 9 starts the header text, `##fileformat=VCFv4.1\n...`, and the last
  byte of the `l_text` bytes is a NUL.

The specification puts the header and records inside BGZF blocks, but all
three `.bcf` files in this folder are uncompressed: each starts directly
with `42 43 46` rather than a gzip header. The header of
`BCFVersion22Uncompressed.bcf` includes
`##bcftools_viewCommand=view ... -O u ...`, where `-O u` requests
uncompressed BCF output.

### Header dictionary

BCF replaces names with integer offsets into the header:

- `CHROM` is a 0-based index into the ordered `##contig` lines.
- `FILTER` values are indexes into the filter dictionary; `PASS` is implicit
  index 0. `BCFVersion22Uncompressed.bcf` also writes explicit indexes:
  `##FILTER=<ID=PASS,Description="All filters passed",IDX=0>` and
  `##contig=<ID=1,IDX=0>`, `##contig=<ID=4,IDX=3>`.
- `INFO` and `FORMAT` keys are offsets into the header dictionary in the
  order those lines appear (unless an `IDX` value fixes them).

The text header is otherwise ordinary VCF header text, so `bcftools view -h`
prints lines such as `##fileformat=VCFv4.1` for a `.bcf` file.

### Record layout

Each record is two length-prefixed byte strings: a shared site part and an
individual genotype part. This is the first record of
`BCFVersion22Uncompressed.bcf`, 40 bytes of shared data and zero individual
bytes:

```text
20 00 00 00              l_shared = 32
00 00 00 00              l_indiv = 0
00 00 00 00              CHROM index 0 (contig "1")
63 00 00 00              POS 99 (0-based; VCF POS is 100)
01 00 00 00              rlen = 1 (length of REF)
c3 75 68 43              QUAL float32 = 232.46
00 00                    n_info = 0
02 00                    n_allele = 2 (REF and ALT)
00 00 00                 n_sample = 0 (24-bit little-endian)
00                       n_fmt = 0
17 61                    ID: typed string, length 1, "a"
17 47                    REF: typed string, length 1, "G"
17 41                    ALT: typed string, length 1, "A"
11 00                    FILTER: typed int8, length 1, value 0 (PASS)
```

The shared fields are `CHROM` (int32), `POS` (int32, 0-based), `rlen`
(int32), `QUAL` (float32), `n_info` (uint16), `n_allele` (uint16),
`n_sample` (uint24) and `n_fmt` (uint8), followed by the typed ID, the
`n_allele` typed allele strings, the typed FILTER vector and the `n_info`
key/value pairs. The individual part holds, for each of the `n_fmt` FORMAT
fields, a typed `fmt_key` and a typed value block whose values are stored
by field across all samples rather than sample by sample.

Typed values begin with a descriptor byte: the high nibble is the number of
elements (0 means missing; 15 means an extended length follows as a typed
integer), and the low nibble is the type: 1 int8, 2 int16, 3 int32, 5
float32 and 7 char/string. Thus `17 61` is one char (`a`), `11 00` is one
int8 (0), and `15 00 00 00 00` would be one float32.

### The files here

- `BCFVersion22Uncompressed.bcf`: 1636 bytes, BCF 2.2, uncompressed, header
  `l_text = 570`, 26 records on contigs 1 to 4, no sample columns. The
  first three records decode to `1 100 a G A 232.46 PASS .`,
  `1 199 b GG G 232.46 PASS .` and `1 200 c G A 232.46 PASS .`. `bcftools view`
  reads this file.
- `serialization_test.bcf` and `VcfThatLacksAnIndex.bcf`: byte-identical
  duplicates (7490 bytes), magic `BCF` version 2.1 (`42 43 46 02 01`), also
  uncompressed. Their 4815-byte header has three samples (`NA12878`,
  `NA12891`, `NA12892`) and FORMAT definitions for `GT`, `AD`, `DP`, `GQ`,
  `PL` and `TP`. The first record has `l_shared = 167`, `l_indiv = 57`,
  CHROM index 0, POS 0-based 8216711, ID `rs11121115`, REF `A`, ALT `G`,
  `n_sample = 3` and `n_fmt = 6`. htslib 1.19 / bcftools 1.18 rejects the
  2.1 magic with `Invalid BCF2 magic string: only BCFv2.2 is supported`.
- `serialization_test.bcf.idx`: a htsjdk Tribble index, magic `TIDX`
  followed by version 1; it is not a CSI index and is not used by bcftools.
  It embeds an absolute path from the machine that created it.
- `index.bcf.csi` and `ex2.bgzf.bcf.csi`: CSI index files, each
  BGZF-compressed and expanding to magic `CSI\1`. `index.bcf.csi` has
  `min_shift = 14`, `depth = 5`; `ex2.bgzf.bcf.csi` has `min_shift = 14`,
  `depth = 6`. Neither matching BCF is present in this folder.

### Things a reader must cope with

- **All BCFs here are uncompressed.** The format is normally a series of
  BGZF blocks with an EOF marker, but these files are plain binary BCF
  streams. A parser that assumes a gzip wrapper at byte 0 will fail; a
  parser that only reads uncompressed BCF will fail on real `-Ob` output.
- **BCF 2.1 is not BCF 2.2.** The magic byte differs (`01` versus `02`) and
  current htslib refuses 2.1. The two duplicate 2.1 files here can still be
  recognised by their magic and header, but `bcftools view` will not open
  them.
- **POS is 0-based in the binary.** `BCFVersion22Uncompressed.bcf` stores
  99 and displays as VCF POS 100.
- **Offsets depend on the header.** CHROM, FILTER, INFO and FORMAT are
  integers into dictionaries built from header line order or `IDX` fields.
  Removing or reordering header lines without recoding the records changes
  their meaning.
- **Typed values, not fixed columns.** Every value after the fixed record
  header carries a length/type descriptor byte. The length nibble is capped
  at 15; larger vectors use a second typed integer.
- **Index sidecars are heterogeneous.** `.csi` is a BGZF-compressed CSI
  index for BGZF-compressed, coordinate-sorted BCF. `.idx` is htsjdk's
  `TIDX` format and embeds a stale absolute path. `VcfThatLacksAnIndex.bcf`
  has no index at all, and the two `.csi` files here have no companion BCF.

## Sources

- [VCFv4.4 specification, BCF2 section](https://samtools.github.io/hts-specs/VCFv4.4.pdf#bcf):
  magic and version bytes, header layout, dictionary offsets, `l_shared`
  and `l_indiv`, record fields, typed value descriptor and genotype
  encoding.
- [VCFv4.4 LaTeX source](https://github.com/samtools/hts-specs/blob/master/VCFv4.4.tex):
  the BCF2 type encoding tables and the rule that `n_sample` is a 24-bit
  value followed by `n_fmt`.
- [bcftools documentation](https://www.htslib.org/doc/bcftools.html):
  converting between VCF and BCF with `-Ob`/`-Ou` and indexing with CSI.
- [htsjdk variant test resources](https://github.com/samtools/htsjdk/tree/master/src/test/resources/htsjdk/variant)
  and [htslib test data](https://github.com/samtools/htslib/tree/develop/test):
  origin of the BCF files and index sidecars.
