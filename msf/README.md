# GCG MSF

MSF (Multiple Sequence/Alignment Format, of the classic Genetics Computer Group
Wisconsin Package, 1983–) stores an alignment as an interwoven block table with a
checksum header. Still parseable by Bio.AlignIO ('msf'), Clustal Omega, MEGATBL and
many converters.

**Files here (3):**

```text
DOA_prot.msf                                                      4.8 KB
README.md                                                         5.3 KB
W_prot.msf                                                        2.3 KB
```

**Where they come from:** `DOA_prot.msf`, `W_prot.msf` from [Biopython Tests/msf](https://github.com/biopython/biopython/tree/master/Tests/msf).

**Reference files:** Format reference: the GCG/Wisconsin manual (MSF format appendix).

## The format, header and blocks

An MSF file opens with a type line, `!!AA_MULTIPLE_ALIGNMENT` for amino acids
or `!!NA_MULTIPLE_ALIGNMENT` for nucleotides, then a metadata line and a
header block that ends with `//`. The top of `W_prot.msf`:

```text
!!AA_MULTIPLE_ALIGNMENT

   MSF: 99  Type: P  Oct 18, 2017  11:35  Check: 0 ..

 Name: W*01:01:01:01    Len:    99  Check: 7236  Weight:  1.00
 Name: W*01:01:01:02    Len:    99  Check: 7236  Weight:  1.00
 Name: W*01:01:01:03    Len:    99  Check: 7236  Weight:  1.00
...
//
```

The metadata line ends with `..`. Biopython's parser describes its fields as
`<optional text> MSF: <int> Type: <letter> <optional date> Check: <int> ..`,
where `MSF` is the alignment column count, `Type: P` is protein and `Type: N`
is nucleotide. Here `MSF: 99` matches the alignment, the date is
`Oct 18, 2017  11:35`, and the file checksum is `0`. Each `Name:` line gives
the sequence name, `Len`, a per-sequence GCG checksum (`Check`), and
`Weight:  1.00`.

After `//` the alignment is written in interleaved blocks. Each block has one
line per sequence, names right-aligned in the name column, and groups of 10
columns separated by spaces. The first block of `W_prot.msf`:

```text
  W*01:01:01:01  GLTPFNGYTA ATWTRTAVSS VGMNIPYHGA SYLVRNQELR SWTAADKAAQ
  W*01:01:01:02  GLTPFNGYTA ATWTRTAVSS VGMNIPYHGA SYLVRNQELR SWTAADKAAQ
        W*02:01  GLTPSNGYTA ATWTRTAASS VGMNIPYDGA SYLVRNQELR SWTAADKAAQ
```

`W_prot.msf` has 11 sequences and 99 columns (50 in the first block, 49 in the
second). Rows whose `Len` is 93, such as `W*02:01`, simply stop after 43
characters in the final block instead of being padded with gap characters.
There are no gaps in `W_prot.msf`.

`DOA_prot.msf` has 12 sequences and shows gaps as periods. In its first block
`DOA*01:01:03` begins with two groups of ten dots:

```text
   DOA*01:01:01  MALRAGLVLG FHTLMTLLSP QEAGATKADH MGSYGPAFYQ SYGASGQFTH
   DOA*01:01:03  .......... .......... ........DH MGSYGPAFYQ SYGASGQFTH
      DOA*01:02  MALRAGLVLG FHTLMTLLSP QEAGATKADH MGSYGPAFYQ SYGASGQFTH
```

Only `.` is used for gaps in these two files (56 dots in `DOA_prot.msf`,
none in `W_prot.msf`). Biopython's parser notes that original GCG output used
`~` for missing data at sequence ends and `.` for internal gaps, and that its
parser converts both to `-`. The letter `X` also appears in
`DOA*01:04N` (`...NLMRNSCSLW TX`).

The `MSF` value is not trustworthy in every file. `DOA_prot.msf` says
`MSF: 62`, yet its longest rows have `Len: 250` and the body has 250
alignment columns. `DOA*01:04N` has `Len: 62`: its row appears in the first
two blocks (50 plus 12 characters) and is absent from the last three blocks,
which therefore contain only 11 rows each and are separated by two blank
lines. Biopython's `MsfIO` parser checks the `MSF` value against the largest
`Len` and raises `ValueError` on this mismatch; its source cites IMGTHLA
issue 201 for broken MSF headers.

### Things a reader must cope with

- **Header, not just rows.** Read the `MSF:` line for the column count and
  type, and the `Name:` lines for sequence order and lengths. The header ends
  at `//`, followed by a blank line.
- **Dots are gaps, tildes may be gaps.** In these files only `.` appears, but
  parsers following GCG output should also accept `~` as missing data.
- **No dash gaps.** A reader that only recognizes `-` sees no gaps in these
  files; `.` must be treated as a gap character.
- **Ragged final blocks and missing rows.** Rows may stop before the full
  alignment length (`W*02:01` at 93 of 99), and a short sequence can be absent
  from later blocks entirely (`DOA*01:04N` after column 62). Do not expect a
  fixed number of lines or exactly one blank line between blocks.
- **The `MSF` column count may disagree with `Len`.** Prefer the sequence rows
  or the maximum `Len` over the `MSF` value when they conflict, as in
  `DOA_prot.msf`.
- **Names contain punctuation.** `W*01:01:01:01` and `DOA*01:01:02:01` use
  `*` and `:`; names have no spaces and are separated from sequence by
  whitespace, so split on whitespace, not on punctuation.

## Sources

- [Biopython `Bio.AlignIO.MsfIO` documentation](https://biopython.org/docs/latest/api/Bio.AlignIO.MsfIO.html)
  and [`Bio.Align.msf`](https://biopython.org/docs/latest/api/Bio.Align.msf.html):
  MSF header fields, `MSF` versus `Len` checking, `.`/`~` gap handling, and
  notes on broken IMGTHLA examples.
- [EMBOSS Sequence Formats, GCG MSF](https://emboss.sourceforge.net/docs/themes/SequenceFormats.html):
  the GCG MSF format entry.
- [ANHIG/IMGTHLA issue 201](https://github.com/ANHIG/IMGTHLA/issues/201):
  the broken MSF header case cited by the Biopython parser.
