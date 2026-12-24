# UCSC nib

.nib is the older UCSC 4-bit-per-base nibble format (Kent, 2002), the direct
predecessor of 2bit: fixed-width binary with packed IUPAC letters, big- or little-endian.
Superseded everywhere but still readable by old kent tools.

**Files here (3):**

```text
README.md                                                         3.7 KB
test_even_bigendian.nib                                           0.0 KB
test_even_littleendian.nib                                        0.0 KB
```

**Where they come from:** Big- and little-endian files plus their FASTA twin from [Biopython Tests/Nib](https://github.com/biopython/biopython/tree/master/Tests/Nib).

**Reference files:** `fasta/test_even.fa` is the FASTA twin; format in kent source `nib.c`.

## The format, nibble by nibble

Both files are 33 bytes: an 8-byte header followed by 25 bytes of packed bases for a
50-base sequence.

| Offset | Size | Field | Big-endian file | Little-endian file |
|---|---|---|---|---|
| 0 | 4 | signature 0x6BE93D3A | `6b e9 3d 3a` | `3a 3d e9 6b` |
| 4 | 4 | sequence size in bases | `00 00 00 32` = 50 | `32 00 00 00` = 50 |
| 8 | 25 | packed bases | same bytes | same bytes |

The hexdumps show the only difference between the two files:

```text
test_even_bigendian.nib
00000000: 6be9 3d3a 0000 0032 c232 23ab 99b9 43b1  k.=:...2.2#...C.
00000010: 2988 32c0 2813 01b9 1a91 a3c9 3c90 8348  ).2.(.......<..H
00000020: 33                                       3

test_even_littleendian.nib
00000000: 3a3d e96b 3200 0000 c232 23ab 99b9 43b1  :=.k2....2#...C.
00000010: 2988 32c0 2813 01b9 1a91 a3c9 3c90 8348  ).2.(.......<..H
00000020: 33                                       3
```

Kent's `nib.c` reads each payload byte as two bases: the high nibble is the first
base, the low nibble the second. The nibble codes are 0=T, 1=C, 2=A, 3=G, 4=N, and bit
0x8 marks a masked (lowercase) base. Thus the first payload byte `c2` decodes to `n`
(0xC = N with the mask bit) followed by `A` (2 = A, unmasked). Reading the 25 payload bytes this
way gives the full sequence, identical in both files:

```text
nAGAAGagccgcNGgCActtGAnTAtCGTCgcCacCaGncGncTtGNtGG
```

The sequence length in the header is 50 bases; the payload is 25 bytes, `ceil(50 / 2)`.
For an odd length the final base occupies the high nibble of the last byte, as in
Kent's `nib.c`.

### Things a reader must cope with

- **Byte order is not marked.** The signature `0x6BE93D3A` is stored in the file's own
  byte order: the big-endian file begins `6b e9 3d 3a` and the little-endian file
  begins `3a 3d e9 6b`. The size field tells you the order as well: 50 is
  `00 00 00 32` in one and `32 00 00 00` in the other.
- **One sequence per file, and no name stored.** Unlike 2bit there is no sequence
  index; the sequence name comes from the file name or the `file:start-end` style spec
  that Kent tools accept.
- **Packed letters include N and masking.** A nibble is 4 bits, not 2, so 0=T, 1=C,
  2=A, 3=G, 4=N plus an 0x8 mask bit for lowercase. The decoded sequence above
  contains both uppercase and lowercase bases, and N.
- **The header size is in bases, not bytes.** The file is 33 bytes, not 50 or 58.

## Sources

- [Kent source `src/lib/nib.c`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/lib/nib.c):
  header verification and byte swapping, the high-nibble-first unpacking, the
  odd-length rule and the masked-base bit.
- [Kent source `src/inc/sig.h`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/inc/sig.h):
  `nibSig` = 0x6BE93D3A.
- [Kent source `src/inc/nib.h`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/inc/nib.h):
  the `NIB_MASK_MIXED` option and the 4-bit representation.
- [Biopython `Tests/Nib`](https://github.com/biopython/biopython/tree/master/Tests/Nib):
  source of the two sample files.
