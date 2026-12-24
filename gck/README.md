# GeneConstructionKit

.gck is the binary project format of Textco's GeneConstructionKit (1990s), still
used for cloning annotations and readable by Biopython.

**Files here (2):**

```text
README.md                                                         6.2 KB
artificial.gck                                                    1.5 KB
```

**Where they come from:** `artificial.gck` from [Biopython Tests/Gck](https://github.com/biopython/biopython/tree/master/Tests/Gck).

**Reference files:** Format reference: Biopython's GCK parser documentation.

## The format, binary fields

`artificial.gck` is 1565 bytes and holds one construct with the 12-base sequence
`ACGTACGTACGT`, two features, two restriction sites and one version comment.
All multi-byte integers are big-endian. The file is a 24-byte file header
followed by length-prefixed packets, string records and fixed-size blocks:

```text
00000000: 0000 000c 0000 000c 0000 0000 0000 0000  ................
00000010: 0000 0000 0000 0000 0000 0010 0000 000c  ................
00000020: 4143 4754 4143 4754 4143 4754 0000 0002  ACGTACGTACGT....
00000030: 3030 0000 00be 0000 000c 0002 0000 0002  00..............
000000f0: 0000 0000 0846 6561 7475 7265 4100 0000  .....FeatureA...
00000100: 1053 616d 706c 6520 6665 6174 7572 6520  .Sample feature 
00000110: 4108 4665 6174 7572 6542 0000 0010 5361  A.FeatureB....Sa
000005f0: 0000 0000 0000 0000 0000 0010 5361 6d70  ............Samp
00000600: 6c65 2063 6f6e 7374 7275 6374 0000 0000  le construct....
00000610: 0000 0000 0000 0000 0000 0000 00         .............
```

The 24-byte header has `00 00 00 0c` at offsets `0x00` and `0x04` and zeros
elsewhere; the reader skips it. Each packet starts with a 4-byte length, then
the data. Walking the file gives this structure:

| Offset | Length | Content |
|---|---|---|
| `0x18` | 16 | Sequence packet: 4-byte sequence length `12`, then `ACGTACGTACGT` |
| `0x2c` | 2 | Unknown packet with bytes `30 30` (`00`), skipped |
| `0x32` | 190 | Features packet: sequence length `12`, `uint16` feature count `2`, then 2 records of 92 bytes |
| follows | 58 | Feature names and comments: `FeatureA`, `Sample feature A`, `FeatureB`, `Sample feature B` |
| `0x12e` | 182 | Restriction sites packet: sequence length `12`, `uint16` site count `2`, then 2 records of 88 bytes |
| follows | 50 | Site names and comments: `Site I`, `Sample site I`, `Site II`, `Sample site II` |
| `0x21a` | 2 | Unknown packet with bytes `30 30` (`00`), skipped |
| `0x220` | 2 + 260 | Version count `1` (`uint16`), then one 260-byte version block |
| `0x326` | 4 + 15 | Version comment flag `1`, then 4-byte length `15` and `Initial version` |
| `0x339` | 706 | Fixed-size unknown block, all zeros in this file |
| `0x5fb` | 17 | Construct name: 1-byte length `16` and `Sample construct` |
| `0x60c` | 17 | Flags block; final byte `0` means linear topology |

Each 92-byte feature record is unpacked into start, end, type, strand, a name
flag, a comment flag and a version number. In this file the records are:

| Feature | Start | End | Type | Strand | Name | Comment | Version |
|---|---|---|---|---|---|---|---|
| `FeatureA` | 2 | 6 | 0 | 2 | 1 | 1 | 0 |
| `FeatureB` | 7 | 11 | 110 | 1 | 1 | 1 | 0 |

The names and comments do not live inside the feature packet: after the packet,
each feature with `has_name` has a one-byte Pascal string (`08` then
`FeatureA`), and each with `has_comment` has a 4-byte length followed by the
text (`00 00 00 10` then `Sample feature A`). The site records are 88 bytes and
similarly store start, end and name/comment flags; the two sites are 1 to 5
(`Site I`, `Sample site I`) and 6 to 8 (`Site II`, `Sample site II`).

### Things a reader must cope with

- **Binary and big-endian.** All packet lengths, string lengths, sequence lengths
  and fields are big-endian (`>` in Python `struct`). The file has no text
  header or magic string; offsets 0 and 4 happen to hold `12` in this sample.
- **Packet types are positional, not tagged.** There is no type identifier in a
  packet. The reader knows that the first packet is the sequence, the next is an
  unknown packet, the next is features, and so on. Do not search for a tag.
- **Unknown packets must be skipped by length.** Two 2-byte packets contain
  ASCII `00` (`30 30`) at `0x2c` and `0x21a`. Treat them as reserved data and
  advance by their length instead of trying to interpret them.
- **Names and comments follow their packet.** Fixed-size feature and site arrays
  are followed by variable-length strings in record order. A reader that reads
  only the 92-byte (or 88-byte) records will miss labels; one that assumes the
  strings are inside the packet will misplace the next packet.
- **The version section is not a normal packet.** It starts with a 2-byte count
  rather than a 4-byte length, then `count * 260` bytes of version blocks, then
  an optional comment per version. After that comes a fixed 706-byte block with
  no length prefix, then the construct name and a 17-byte flags block.
- **Feature type and strand are encoded as numbers in this sample.** Biopython
  maps `type > 0` to `CDS` and `0` to `misc_feature`, and `strand == 1` to the
  reverse strand while other values are treated as forward. The second feature
  has type `110` and strand `1`; the first has type `0` and strand `2`.
- **Multiple versions are possible.** Each feature record has a version field;
  this file uses version `0` for both features. Biopython keeps only the most
  recent version (`version <= 0`), so readers that need history must handle
  the other versions themselves.
- **One sequence per file.** The sequence packet holds a single sequence, and
  Biopython's `GckIterator` is documented to yield one record per file. The
  topology comes from the last byte of the 17-byte flags block; here it is `0`
  (linear).

## Sources

- [Biopython GCK format documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.GckIO.html):
  the parser and field layout used to read `.gck` files.
- [Biopython `GckIO.py` source](https://github.com/biopython/biopython/blob/master/Bio/SeqIO/GckIO.py):
  packet sizes, feature and site record layouts, version blocks and topology.
- [Biopython Tests/Gck](https://github.com/biopython/biopython/tree/master/Tests/Gck):
  the directory containing `artificial.gck`.
