# SFF

SFF (Standard Flowgram Format) is the Roche/454 sequencer container: per-read
flow-order intensities converted on the fly to nucleotide flowgrams with quality and
trimming metadata. Used from 2005 to ~2016; `sfffile`, `sffinfo`, pyrosequencing
pipelines and Biopython's SFF reader handle it. It also includes the exported FASTA +
QUAL pair for the same reads — demonstrating the classic 'sff vs fa/qual' pair.

**Files here (6):**

```text
E3MFGYR02_random_10_reads.fasta                                   3.1 KB
E3MFGYR02_random_10_reads.qual                                    7.7 KB
E3MFGYR02_random_10_reads.sff                                    17.2 KB
E3MFGYR02_random_10_reads.sff.gz                                  9.1 KB
README.md                                                         7.5 KB
greek.sff                                                        63.8 KB
```

**Where they come from:** From [Biopython Tests/Roche](https://github.com/biopython/biopython/tree/master/Tests): `E3MFGYR02_random_10_reads.sff` variants (with/without index, gzipped), `greek.sff` and the exported `fasta`/`qual` pair.

**Reference files:** `E3MFGYR02_random_10_reads.fasta` + `.qual` are the companion exports of the sff. Format documented by Roche/454 (`SFF.spec`).

## The format, header, reads and index

An SFF file is big-endian binary. `E3MFGYR02_random_10_reads.sff` starts with
a 440-byte common header. The first 64 bytes are:

```text
00000000: 2e73 6666 0000 0001 0000 0000 0000 41b8  .sff..........A.
00000010: 0000 02fc 0000 000a 01b8 0004 0190 0154  ...............T
00000020: 4143 4754 4143 4754 4143 4754 4143 4754  ACGTACGTACGTACGT
00000030: 4143 4754 4143 4754 4143 4754 4143 4754  ACGTACGTACGTACGT
```

The fields at the start are:

| Offset | Bytes | Value | Meaning |
|---|---|---|---|
| `0x00` | 4 | `2e 73 66 66` | magic `.sff` |
| `0x04` | 4 | `00 00 00 01` | version 1 |
| `0x08` | 8 | `00 00 00 00 00 00 41 b8` | index offset 16824 |
| `0x10` | 4 | `00 00 02 fc` | index length 764 |
| `0x14` | 4 | `00 00 00 0a` | number of reads 10 |
| `0x18` | 2 | `01 b8` | header length 440 |
| `0x1a` | 2 | `00 04` | key length 4 |
| `0x1c` | 2 | `01 90` | number of flows 400 |
| `0x1e` | 1 | `01` | flowgram format 1 |

Immediately after that byte comes the flow cycle, one character per flow:
`TACG` repeated 100 times (400 bytes), then the 4-byte key sequence `TCAG`,
then null padding to the header length. The rule is 31 + number of flows +
key length, rounded up to a multiple of 8: 31 + 400 + 4 = 435, rounded to
440. The first flow characters appear at `0x1f`, and `TCAG` starts at byte
431.

**Read records.** Each read starts with a 16-byte fixed header
`>2HI4H`: read header length, name length, number of bases, clip quality
left, clip quality right, clip adapter left and clip adapter right. The
first read of this file has:

| Field | Value |
|---|---|
| read header length | 32 |
| name length | 14 |
| number of bases | 265 |
| clip quality left | 5 |
| clip quality right | 264 |
| clip adapter left / right | 0 / 0 |
| name | `E3MFGYR02JWQ7T` |

The name is followed by null padding to the 32-byte read header length
(16 + 14 = 30, plus 2 bytes). After that come, in order:

1. 400 flowgram values of 2 bytes each (800 bytes), big-endian. The first
   ten are `(84, 1, 123, 5, 8, 91, 11, 282, 97, 32)`. These are raw
   intensities; rounding each to the nearest 100 and dividing by 100 gives
   `[1, 0, 1, 0, 0, 1, 0, 3, 1, 0]`, and the rounded values over all 400
   flows sum to 265, the read's base count.
2. A flowgram index of one byte per base (265 bytes, values 0 to 3).
3. The base calls, one ASCII byte per base (265 bytes). This read starts
   `TCAGGGTCTACATGTTGGTTAACC...`: the 4-base key `TCAG` followed by the
   read.
4. The quality scores, one byte per base (265 bytes, raw Phred values),
   with no offset. For this read the first four values are `23, 24, 26, 38`
   and the following 260 values are `31, 11, 27, 28, 25, 28, ...`, matching
   the `.qual` export.

The whole record is padded with nulls to an 8-byte boundary: 32 + 800 +
3 x 265 = 1627 bytes, plus 5 padding bytes = 1632. The next read header is
at offset 440 + 1632 = 2072. Because `clip_qual_left` is 5 and
`clip_qual_right` is 264, the trimmed read is sequence positions 4 to 263
(1-based 5 to 264): 260 bases starting `GGTCTACAT...`, and the 260 quality
values in `.qual`.

`greek.sff` shows the same layout with different parameters: 24 reads,
800 flows per read, header length 840 (31 + 800 + 4 = 835, rounded to 840),
and read names `alpha`, `beta`, `gamma`, ..., `omega`. Its first read
`alpha` has 395 bases with clip values 5 and 99; `beta` has 145 bases.
The read headers in `greek.sff` are 24 bytes, while those in
`E3MFGYR02_random_10_reads.sff` are 32 bytes, because the name lengths and
padding differ.

**Index and companion exports.** Both files carry an index at the end. In
`E3MFGYR02_random_10_reads.sff`, offset 16824 holds a Roche `.mft1.00`
manifest index: a 16-byte header followed by a 548-byte XML manifest
(`<manifest>...<run_type>454</run_type><accession_prefix>E47WFAY...`) and
a 200-byte sorted read index; the index length field is 764. In `greek.sff`,
offset 65040 holds a `.srt1.00` sorted index of 256 bytes with no XML
manifest, listing the 24 names and their offsets.

`E3MFGYR02_random_10_reads.fasta` and `.qual` contain 10 records each.
The first FASTA header is
`>E3MFGYR02JWQ7T length=260 xy=3946_2103 region=2 run=R_2008_01_09_16_16_00_`.
Its 260 bases are the trimmed sequence above; the QUAL record for the same
name lists the 260 integer quality values, wrapped at 60 numbers per line.
`E3MFGYR02_random_10_reads.sff.gz` is gzip-compressed and decompresses to
the same 17592 bytes as `E3MFGYR02_random_10_reads.sff`.

### Things a reader must cope with

- **Big-endian fields.** All multi-byte header and flowgram values are
  big-endian, unlike mzML binary arrays. Byte order is not recorded in the
  file; it is part of the SFF definition.
- **Variable header lengths and padding.** The common header length and
  each read header length are stored in the file. Names and records are
  padded to 8-byte boundaries (for example the 2-byte padding after the
  14-byte name and 5-byte padding after the first read's qualities). Follow
  the stored lengths rather than fixed offsets.
- **Flowgram values are raw intensities.** They are not homopolymer counts
  directly. Round each value to the nearest 100 and divide by 100 to get
  the flow length; the rounded values sum to the read's base count.
- **Key bases and clipping.** The base array includes the 4-base key `TCAG`
  and can include an extra trailing base; the clip coordinates select the
  exported sequence and qualities. For the first read, clip 5 to 264 gives
  the 260 bases in the FASTA record, not the full 265 bases.
- **Index types differ.** The E3 file has a Roche `.mft1.00` index with an
  XML manifest and sorted list; `greek.sff` has a `.srt1.00` sorted index.
  Both are optional in SFF and have different internal layouts.
- **Compression wrapper.** `.sff.gz` is ordinary gzip around a complete SFF
  file, not a different SFF variant.

## Sources

- [NCBI Trace Archive formats](https://www.ncbi.nlm.nih.gov/Traces/trace.cgi?cmd=show&f=formats&m=doc&s=formats):
  the SFF specification and related sequencing formats.
- [Biopython `Bio.SeqIO.SffIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.SffIO.html):
  the reader, trimming, flowgram values and Roche index details.
- [Biopython Tests](https://github.com/biopython/biopython/tree/master/Tests):
  source of the SFF files and their FASTA/QUAL exports.
