# xDNA

.xdna/.xprt are the binary plasmid-map format of Ben Haller's xDNA viewer,
supported by Serial Cloner, pLann and now Biopython's SeqIO.

**Files here (3):**

```text
README.md                                                         6.1 KB
sample-a.xdna                                                     1.2 KB
sample-b.xdna                                                     1.2 KB
```

**Where they come from:** `sample-a.xdna`, `sample-b.xdna` from [Biopython Tests/Xdna](https://github.com/biopython/biopython/tree/master/Tests/Xdna).

**Reference files:** Format reference: Biopython's `Bio.SeqIO` xdna documentation.

## The format, binary header and features

An `.xdna` file holds one sequence. The header is a fixed 112 bytes, all
multi-byte integers are big-endian, and the sequence and comment follow
immediately after it. The first 112 bytes and the start of the sequence in
`sample-a.xdna`:

```text
00000000: 0001 0000 0000 0000 0000 0000 0000 0000  ................
00000010: 0000 0000 0000 0000 0000 0000 0000 03e8  ................
...
00000060: 0000 0011 0000 0000 0000 0000 0000 00ff  ................
00000070: 6163 7474 6763 7461 7461 6363 6363 6763  acttgctataccccgc
```

Biopython unpacks the header as `>BBB25xII60xI12x`. The fields are:

| Offset | Size | Value in these files |
|---|---|---|
| 0 | 1 | version 0 (`sample-a` and `sample-b`) |
| 1 | 1 | sequence type: 1 = DNA in both |
| 2 | 1 | topology: 0 = linear in `sample-a`, 1 = circular in `sample-b` |
| 3 to 27 | 25 | padding |
| 28 to 31 | 4 | sequence length: `00 00 03 e8` = 1000 in both |
| 32 to 35 | 4 | `neg_length`: 0 in both |
| 36 to 95 | 60 | padding |
| 96 to 99 | 4 | comment length: `00 00 00 11` = 17 in both |
| 100 to 111 | 12 | padding |
| 112 | length | sequence, ASCII lowercase |

The sequence occupies 1000 bytes from offset 112, and the 17-byte comment
follows it: `Sample sequence A` in `sample-a.xdna` and `Sample sequence B` in
`sample-b.xdna`. There is no separate sequence-name field; Biopython takes
the first word of the comment as the record name (`Sample`) and the full
comment as the description. The `neg_length` field is described in
Biopython's source as the length of the part of the sequence before the
origin nucleotide 1 in DNA Strider; Serial Cloner writes zero, and both
samples here are zero. Biopython's type table maps value 1 or 2 to DNA, 3 to
RNA and 4 to protein; both files here are type 1.

An optional annotation section may follow the comment. Biopython reads one
byte to check whether the section exists and discards that byte; it is `03`
in `sample-a.xdna` and `00` in `sample-b.xdna`. Then come two overhang
specifications and a feature count. In both samples the overhangs are two
Pascal strings `01 30`, that is length 1 followed by the ASCII digit `0`,
meaning no overhang. The next byte is `02`, the number of features. Decoded,
the first feature's Pascal string fields are:

```text
08 "FeatureA"  10 "Sample feature A"  08 "promoter"  02 "50"  03 "150"  01 01 01 01  0b "191,175,22,"
```

That is the first feature in `sample-a.xdna`. The Pascal string format is a
one-byte length followed by that many ASCII bytes, so `08` precedes the
8-character `FeatureA`, `10` precedes the 16-character `Sample feature A`,
`02` precedes `50`, and so on. The fields are name, description, type,
start, end, four flag bytes, and a Pascal string of comma-separated colour
numbers. The flags in the first feature are `01 01 01 01`: byte 1 is the
strand (1 forward, 0 reverse), byte 2 is display, byte 3 has unknown meaning
in Biopython's code, and byte 4 is the arrow flag. Feature coordinates in
the file are 1-based; Biopython subtracts 1 from the start.

The second feature of `sample-a.xdna` is `FeatureB`, description
`Sample feature B`, type `misc_binding`, with start string `700`, end string
`500`, flags `00 01 01 01` and colour `132,164,192,`. Because byte 1 of the
flags is 0, its strand is reverse; Biopython swaps the coordinates and
reports 0-based start 499, end 700, strand -1. `sample-b.xdna` has two
features: `FeatureA`, description `Random origin of replication`, type
`rep_origin`, start `161`, end `241`, flags `01 01 01 01`; and `FeatureB`,
an empty description (`00` length byte), type `terminator`, start `750`,
end `400`, flags `00 01 01 01` (reverse), colour `132,164,192,`.

### Things a reader must cope with

- **Big-endian fixed header with padding.** The header is always 112 bytes,
  not a sequence of adjacent fields. Length values at offsets 28 and 96 are
  4-byte big-endian integers; zero padding fills the gaps.
- **The byte before the overhangs is not the feature count.** After the
  comment, Biopython skips one byte to test for the annotation section. In
  `sample-a.xdna` that byte is `03`, but the file has 2 features; the feature
  count is the `02` after the two overhang strings.
- **Overhangs are signed Pascal strings.** `"0"` means no overhang; a
  positive integer string indicates a 5' overhang and a negative one a 3'
  overhang, per Biopython's reader. The overhang sequence bytes follow a
  non-zero length.
- **Feature strings are length-prefixed, not NUL-terminated.** Each field
  starts with a length byte; an empty description is a `00` length byte, as
  in `sample-b.xdna`'s `terminator` feature.
- **Coordinates are 1-based and reverse features are reversed.** The start
  and end strings can be written with start greater than end; a flag byte of
  0 means reverse strand and Biopython swaps them. Do not assume start is
  always the smaller number in the file.
- **One record per file.** An xDNA file contains a single sequence; there is
  no record separator or count at top level, and the annotation section is
  optional.
- **`.xdna` and `.xprt` share the container.** The sequence-type byte
  distinguishes DNA, RNA and protein; the two files here are DNA (type 1).

## Sources

- [Biopython `Bio.SeqIO.XdnaIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.XdnaIO.html):
  the 112-byte header layout, type and topology tables, optional overhangs
  and feature records, and the Pascal string encoding.
- [Biopython Xdna test files](https://github.com/biopython/biopython/tree/master/Tests/Xdna):
  the provenance of `sample-a.xdna` and `sample-b.xdna`.
