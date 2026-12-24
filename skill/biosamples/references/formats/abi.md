# ABIF chromatograms

ABIF (Applied Biosystems Inc. Format) is the binary container for Sanger capillary
sequencing traces: peak intensity arrays, sample metadata and the sequence string;
replaced the older proprietary trace formats from 1996 on. The related `.fsa` variant is
the same container in fragment-analysis/GeneMapper use. Read by Chromas/FinchTV, SeqTrace,
phred, and Biopython's `SeqIO` ABI parser.

**Files here (6):**

```text
310.ab1                                                         216.9 KB
3100.ab1                                                        204.3 KB
3730.ab1                                                        293.0 KB
README.md                                                         7.7 KB
fake.ab1                                                          0.0 KB
test.fsa                                                         76.3 KB
```

**Where they come from:** Ten `.ab1` traces (310, 3100, 3730 instruments) plus `test.fsa` from [Biopython Tests/Abi](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file; the [ABIF v4 spec](https://www.appliedbiosystems.com/) is a vendor PDF.

## The format, binary header and directory

ABIF is binary and big-endian. The first 32 bytes of `3730.ab1` are:

```text
00000000: 4142 4946 0065 7464 6972 0000 0001 03ff  ABIF.etdir......
00000010: 001c 0000 007b 0000 0e00 0004 85d3 0000  .....{..........
```

The first 128 bytes are the file header. Bytes 0 to 3 are the magic `ABIF`;
bytes 4 and 5 are the version, `0x0065` = 101. Starting at byte 6 is a
28-byte directory entry for the root directory:

| Offset | Bytes | Decoded value |
|---|---|---|
| 6 to 9 | `7464 6972` | tag name `tdir` |
| 10 to 13 | `0000 0001` | tag number 1 |
| 14 to 15 | `03ff` | element type 0x03ff (directory) |
| 16 to 17 | `001c` | element size 28 |
| 18 to 21 | `0000 007b` | number of entries 123 |
| 22 to 25 | `0000 0e00` | data size 3584 |
| 26 to 29 | `0004 85d3` | data offset 296403 |
| 30 to 33 | `0000 0000` | handle 0 |

At offset 296403 is the directory: 123 entries of 28 bytes each, for 82
distinct tag names. Each entry has the same layout as the root entry:
4-character tag name, 4-byte tag number, 2-byte element type, 2-byte element
size, 4-byte number of elements, 4-byte data size, 4-byte data offset, and a
4-byte handle. The 28-byte entry for `PBAS` number 1 in `3730.ab1` is:

```text
50 42 41 53 00 00 00 01 00 02 00 01 00 00 04 8d 00 00 04 8d 00 04 58 38 00 00 00 00
```

It decodes as tag `PBAS`, number 1, element type 2 (char), element size 1,
1165 elements, data size 1165, data offset 0x45838 = 284728, handle 0. The
data at that offset is the 1165-character base-call string.

When the data size is 4 bytes or less, the value is stored inline in the
4-byte data-offset field, starting at its first byte. The `FWO_` entry has
element size 1, 4 elements, data size 4 and `data offset` bytes `47 41 54 43`
= `GATC`. `MODL` stores `3730` inline, and `Dye#` stores the value 4 in the
first two bytes of its offset field. A reader must test data size against 4
before treating the offset as a file position.

The main tags in the three `.ab1` files are:

| Tag | Observed content |
|---|---|
| `PBAS` | base calls, 1 character per base (868 in `310.ab1`, 795 in `3100.ab1`, 1165 in `3730.ab1`) |
| `PCON` | one quality byte per base call, length matching `PBAS` |
| `PLOC` | peak positions, one 16-bit integer per base call |
| `DATA` 1 to 4 | four dye trace arrays of signed 16-bit integers |
| `DATA` 5 to 12 | further trace arrays, shorter than `DATA` 1 to 4 |
| `DyeN`, `Dye#` | dye names and dye count; `310.ab1` names Joe, Fam, Tamra, Rox |
| `MODL`, `APrN` | instrument model and analysis protocol strings |
| `SVER` | software version strings |
| `RunN`, `LIMS`, `CMNT` | run name, LIMS value and comment |

In `3730.ab1`, `PBAS` 1 begins `GGGCGAGCKYYAYATTTTGGCAAGAATTGAGCTCTATGGC`
and includes IUPAC ambiguity letters such as `K` and `Y`. The first bytes of
`PCON` 1 are `20 3 4 4 4 6 4 4 0 0 0 6 0 10 20 26 22 17 21 31`, and the first
`PLOC` values are `2 13 38 51 67 78 92 118 138 162`. `DATA` 1 has 16961
signed 16-bit values and begins `ff ff ff f1 00 0b 00 01 ff fe ...`, which
is -1, -15, 11, 1, -2, ...; `DATA` 5 has 1194 values and `DATA` 9 has 16302.
In `310.ab1`, `PBAS` starts `TGATNTTNACNNTTTTGAANCANTGAGTT`, and every
`PCON` byte is 0 (868 zero bytes) even though `PBAS` has 868 calls. In
`3100.ab1`, `PBAS` starts `CAAGATTGCATTCATGATCTACGATTACTAGCGATTCCAG`.

`fake.ab1` is not ABIF at all: its 26 bytes are the ASCII text

```text
00000000: 5468 6973 2069 7320 6120 6661 6b65 2074  This is a fake t
00000010: 7261 6365 2066 696c 650a                 race file.
```

A reader should check the `ABIF` magic and reject the file. `test.fsa` is a
real ABIF container (version 101, 83 directory entries, 53 distinct tag
names) but has no `PBAS`, `PCON` or `PLOC` tags; it has `DATA` 1 to 4 with
8531 elements each and fragment-analysis tags such as `CTID`, `CTNM`, `CTTL`,
`DSam` and `GTyp`. It is the fragment-analysis `.fsa` flavour of the same
container, not a base-called sequencing trace.

### Things a reader must cope with

- **Byte order and structure.** All integers are big-endian. The directory
  entries are 28 bytes; the root entry itself starts at byte 6, not after a
  separate fixed header format that ignores the directory.
- **Inline values.** Data of 4 bytes or fewer is stored inside the directory
  entry's data-offset field, not at a file offset. The example above shows
  both `GATC` and a 2-byte `Dye#` value laid out this way.
- **Directory size is padded.** The root entry in `3730.ab1` says 123
  entries and a data size of 3584, but 123 x 28 is only 3444. The extra 140
  bytes after the declared entries are zeros. Iterate by the entry count
  rather than by the data size.
- **Repeated tag names.** A tag is identified by name plus tag number.
  `PBAS`, `PCON` and `PLOC` each appear twice, as number 1 and number 2, with
  identical bytes in all three `.ab1` files; `DATA` appears 12 times, as
  numbers 1 through 12. `DyeN` has numbers 1 through 4.
- **Quality is raw bytes.** `PCON` is not decimal text; its bytes are quality
  values (20, 3, 4... in `3730.ab1`). `310.ab1` has all-zero quality bytes,
  so a reader must not assume every `.ab1` carries usable quality scores.
- **Base calls are not always ACGT.** `PBAS` can contain `N` (`310.ab1` has
  many) and IUPAC ambiguity letters (`K`, `Y` in `3730.ab1`).
- **Trace array lengths differ.** `DATA` 1 to 4 have 10200 elements in
  `310.ab1`, 10674 in `3100.ab1` and 16961 in `3730.ab1`, while `DATA` 5 to
  8 are much shorter (318, 569 and 1194 elements respectively). Do not assume
  four trace arrays of equal length or that every `DATA` tag has the same
  length as `PBAS`.
- **`.fsa` is not a sequence trace.** `test.fsa` has the ABIF magic but lacks
  the base-call tags; readers that only look for the magic will treat it as
  an empty sequencing read rather than a fragment-analysis file.
- **Fake or truncated inputs.** `fake.ab1` has no magic and must fail cleanly;
  the real files end with their directory at the end of the file (for
  `3730.ab1`, directory offset 296403 plus 3584 bytes is 299987, the file
  size).

## Sources

- [Archived ABIF File Format specification (Applied Biosystems)](http://web.archive.org/web/20180408164747/http://www6.appliedbiosystems.com/support/software_community/ABIF_File_Format.pdf):
  the archived vendor PDF describing the ABIF header, directory entries, tag
  types and data layout.
- [Biopython `Bio.SeqIO.AbiIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.AbiIO.html):
  ABIF parsing, tag extraction, inline data handling, and `.fsa` detection.
- [Applied Biosystems](https://www.appliedbiosystems.com/): vendor site for
  the ABIF format.
