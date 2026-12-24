# BLAST database indexes

makeblastdb/BLAST's binary database index files (`.nhr`, `.nin`, `.nsq`: header,
index, sequence-length lookup) and their FASTA source. `UniVec_Core` is the subset of
NCBI's UniVec vector-contamination database that ships with the primer-detection pipeline;
search tools such as blastn, BLAST's web interface and contamination checkers (e.g.
NCBI's vecscreen) use these index blocks directly.

**Files here (5):**

```text
README.md                                                         8.3 KB
UniVec_Core                                                     725.9 KB
UniVec_Core.nhr                                                 364.6 KB
UniVec_Core.nin                                                  33.1 KB
UniVec_Core.nsq                                                 133.8 KB
```

**Where they come from:** `UniVec_Core` + `.nhr/.nin/.nsq` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples) (originally from NCBI UniVec).

**Reference files:** `UniVec_Core` is the FASTA that `makeblastdb` built these indexes from. Format: the BLAST database docs shipped with BLAST+ (`README.bdb`).

## The format, file by file

The three binary files are the older BLAST nucleotide database format (also
written by BLAST+): `.nhr` holds the sequence headers, `.nin` is the index and
metadata, and `.nsq` holds 2-bit packed nucleotide sequence. `UniVec_Core` is the
FASTA source. It contains 2822 sequences with 536,102 residues in total; the
longest is 48,551 bases and the shortest is 12 bases. The first record is 2736
bases:

```text
>gnl|uv|X66730.1:1-2687-49 B.bronchiseptica plasmid pBBR1 genes for mobilization and replication
CTCGGGCCGTCTCTTGGGCTTGATCGGCCTTCTTGCGCATCTCACGCGCTCCTGCGGCGGCCTGTAGGGC
AGGCTCATACCCCTGCCGAACCGCTTTTGTCAGCCGGTCGGCCACGGCTTCCGGCGTCTCAACGCGCTTT
```

### `.nin`: metadata and offset arrays

The file begins with a header that mixes big-endian 4-byte fields with one
little-endian 8-byte field. Its layout in this file is:

| Offset | Type | Value | Meaning |
|---|---|---|---|
| `0x00` | uint32 BE | `4` | format version |
| `0x04` | uint64 BE | `11` | length of the database name |
| `0x0c` | 11 bytes | `UniVec_Core` | database name |
| `0x17` | uint32 BE | `21` | length of the date string including NUL |
| `0x1b` | 21 bytes | `Mar 4, 2017  7:12 PM\0` | build date string |
| `0x30` | uint32 BE | `2822` | number of sequences |
| `0x34` | uint64 LE | `536102` | total residues |
| `0x3c` | uint32 BE | `48551` | longest sequence |
| `0x40` | arrays | see below | three arrays of 2823 uint32 BE values |

The first 64 bytes are:

```text
00000000: 0000 0004 0000 0000 0000 000b 556e 6956  ............UniV
00000010: 6563 5f43 6f72 6500 0000 154d 6172 2034  ec_Core....Mar 4
00000020: 2c20 3230 3137 2020 373a 3132 2050 4d00  , 2017  7:12 PM.
00000030: 0000 0b06 262e 0800 0000 0000 0000 bda7  ....&...........
```

At `0x40` the file has 2823 + 2823 + 2823 = 8469 big-endian `uint32` values:

- **Header offsets into `.nhr`.** The first values are `0`, `158`, `268`, `372`,
  `479`; the last values are `373173` and `373333`, and `373333` is the size of
  `UniVec_Core.nhr`. There are 2822 sequence offsets plus a final end sentinel.
- **Sequence start offsets into `.nsq`.** The first values are `1`, `686`,
  `1789`, `3113`, `4472`; the last value is `137056`, the size of
  `UniVec_Core.nsq`. The first sequence starts at offset 1, not 0.
- **End of each sequence's packed bases.** For a sequence with no ambiguous
  bases this equals the next sequence's start offset. When ambiguous bases are
  present it points to the start of the trailing ambiguity block described below.
  The array ends with `137056`.

### `.nhr`: sequence headers

`.nhr` stores each header as a length-prefixed record in BLAST's internal
encoding. The first record starts at offset 0 and the second at offset 158, as
the `.nin` offset array says. The first bytes are:

```text
00000000: 3080 3080 a080 1a5f 676e 6c7c 7576 7c58  0.0...._gnl|uv|X
00000010: 3636 3733 302e 313a 312d 3236 3837 2d34  66730.1:1-2687-4
00000020: 3920 422e 6272 6f6e 6368 6973 6570 7469  9 B.bronchisepti
00000030: 6361 2070 6c61 736d 6964 2070 4242 5231  ca plasmid pBBR1
```

The byte `0x5f` (95) just before the text is the title length; the 95 bytes that
follow are the FASTA header without the leading `>`. Each record also contains
the text `BL_ORD_ID` (2822 occurrences, one per header). The marker bytes around
the text are part of BLAST's header encoding; parse by using the `.nin` offset
array rather than scanning for `>` characters.

### `.nsq`: 2-bit packed sequence and ambiguity blocks

`.nsq` starts with a zero byte; sequence 0 starts at offset 1, matching the
first entry of the second `.nin` array. Bases are packed four to a byte, most
significant two bits first, with `A=00`, `C=01`, `G=10`, `T=11`:

```text
00000000: 0076 a5b7 7ea7 e369 7df9 9374 6675 e69a  .v..~..i}..tfu..
00000010: 5eca 929d 3157 9605 9ffb 496b 6946 9f5a  ^...1W....IkiF.Z
00000020: 6dd0 667f 88f5 49ff 6943 579a e4ca 66e9  m.f...I.iCW...f.
```

Byte `0x76` at offset 1 decodes as `01 11 01 10`, which is `CTCG`, the first
four bases of the first FASTA sequence; `0xa5` decodes as `GGCC`, `0xb7` as
`GTCT`, and so on. The packed region of a sequence has `ceil(length/4)` bytes,
plus one extra zero byte when the length is an exact multiple of four: sequence
0 has 2736 bases and occupies bytes 1 through 685, so sequence 1 starts at 686.

Ambiguous bases are not represented in the 2-bit packed region. For the 118
sequences that contain them (2187 residues in total, mostly N), an extra block
follows the packed bases and is pointed to by the third `.nin` array. For the
sequence at index 58 (length 59, ending with `V` and `N` at zero-based positions
57 and 58), the packed part runs from 24066 to 24080 and the 12-byte block at
24081 is:

```text
00 00 00 02 70 00 00 39 f0 00 00 3a
```

The first 4 bytes are a count (`2`), followed by two 4-byte entries whose low
bytes `0x39` (57) and `0x3a` (58) match those ambiguous positions. Decoding the
2-bit bytes alone gives wrong bases at those positions.

### Things a reader must cope with

- **Mixed endianness in `.nin`.** Version, lengths, sequence count, longest
  length and all offset arrays are big-endian, but the 8-byte total residue
  field at `0x34` is little-endian: `26 2e 08 00 00 00 00 00` is 536102, not a
  huge number. Reading every field as big-endian gives nonsense totals.
- **Unusual field alignment.** The dates and strings are not padded to 4-byte
  boundaries: the length field at `0x17` follows an 11-byte name directly, and
  the sequence count begins at `0x30` after a 21-byte date field including its
  NUL. Follow the documented sequence of length-prefixed fields rather than
  assuming aligned offsets.
- **Offsets are needed for `.nhr` and `.nsq`.** `.nsq` does not start its first
  sequence at byte 0, and `.nhr` is not plain text: records use marker bytes and
  length bytes. Use the `.nin` offsets to step through headers and sequences;
  do not scan for `>` or split on newlines.
- **Packed lengths have a special case.** A sequence whose length is a multiple
  of 4 gets one extra zero byte after its packed bases (for example sequence 0,
  2736 bases, uses 685 bytes rather than 684). The third `.nin` array records
  the end of the packed part and disambiguates the extra block.
- **Ambiguous bases require the extra block.** The 2-bit codes still occupy
  space for N, R, Y, V, M and W, but their decoded letters are not the real
  bases; the trailing block gives the positions and codes. A reader that only
  decodes two-bit pairs will silently turn ambiguous bases into A/C/G/T.
- **The FASTA is the authority for sequence names.** `.nhr` stores a 95-byte
  header for the first record, matching the FASTA header without `>`, plus a
  `BL_ORD_ID` token that does not appear in the FASTA file. When exporting
  sequences, keep the FASTA header as the name and use `.nin` only for offsets
  and lengths.

## Sources

- [BLAST Command Line Applications User Manual](https://www.ncbi.nlm.nih.gov/books/NBK279690/):
  `makeblastdb`, BLAST database files and their use by `blastn`.
- [BLAST Help](https://www.ncbi.nlm.nih.gov/books/NBK279684/): NCBI BLAST
  documentation, including database formats and `makeblastdb` options.
- [Py4Bio samples](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples): the
  source directory for `UniVec_Core` and its three index files.
