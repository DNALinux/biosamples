# SAF

SAF (Simple Alignment Format?) is a minimal whitespace-delimited alignment format
supported by Biopython's AlignIO and a handful of tools — useful as a quick
human-editable fallback.

**Files here (2):**

```text
README.md                                                         4.6 KB
saf1.txt                                                          3.6 KB
```

**Where they come from:** `saf1.txt` from [Biopython Tests/Saf](https://github.com/biopython/biopython/tree/master/Tests/Saf).

**Reference files:** Format reference: Biopython `Bio.AlignIO` SAF reader docs.

## The format, block by block

`saf1.txt` is 56 lines with CRLF line endings and no header. It has eight
blocks separated by lines containing only `#`. Each block has six rows for
the taxa `BOVINE`, `HUMAN`, `FILONEOFORMANS`, `MOUSE`, `YEAST` and
`ORENI`, in that order. The first block is:

```text
BOVINE              ...................................MSELDQLRQEAEQLKNQIRDARKAC
HUMAN               ...................................MSELDQLRQEAEQLKNQIRDARKAC
FILONEOFORMANS      ....MQD...........................IQDKIAAARREADGLKDKLRAARDQT
MOUSE               MATDGLH...........................ENETLASLKSEAESLKGKLEEERAKL
YEAST               MAAHQMDSITYSNNVTQQYIQPQSLQDISAVEDEIQNKIEAARQESKQLHAQINKAKHKI
ORENI               .MTEQMT...........................VRGTLKGHSGWVTQIATTPKYPDMIL
#
```

Every row has a taxon name in a 20-character left-justified field, then the
sequence segment starting at column 21 (0-based column 20). The first seven
blocks have 60-character segments; the last block has 12-character
segments:

```text
BOVINE              DSFLKIWN....
HUMAN               DSFLKIWN....
FILONEOFORMANS      DSLLKVWS....
MOUSE               DHTLRVWA....
YEAST               DSTMKIWSPGYQ
ORENI               ............
#
```

Concatenating the eight segments for one taxon gives a 432-column
alignment (`7 * 60 + 12`). The gap character is a period `.`, not a dash.
The six ungapped lengths are:

| Taxon | Length | Gaps |
|---|---|---|
| `BOVINE` | 339 | 93 |
| `HUMAN` | 340 | 92 |
| `FILONEOFORMANS` | 352 | 80 |
| `MOUSE` | 353 | 79 |
| `YEAST` | 423 | 9 |
| `ORENI` | 314 | 118 |

There are no sequence-type, source or metadata lines and no FASTA-style
`>` headers. The file extension is `.txt`.

### Things a reader must cope with

- **CRLF line endings.** Every line ends `\r\n`. Splitting on `\n` alone
  leaves a trailing `\r` on each 60-character segment and on the last
  sequence character; strip `\r` before joining segments.
- **Blocks and the `#` separator.** A line containing only `#` ends each
  block (there are eight such lines, including the last line of the file).
  It is not a FASTA comment or a header; do not skip it without closing the
  current block.
- **Taxa repeated in every block.** Each block lists all six taxa in the
  same order. Join rows by taxon name across blocks; do not treat each
  block as a separate alignment or assume rows are in a fixed order in
  other files.
- **Fixed-width name column.** The name occupies columns 1 to 20 and the
  sequence begins at column 21. Names shorter than 20 characters are
  padded with spaces; the YEAST sequence in the final block fills all 12
  columns with no padding. A last block shorter than the other blocks is
  not padded to 60 characters.
- **Dot gaps.** The alignment uses `.` for gaps, not `-`. The characters
  here are otherwise uppercase letters; there is no missing-data symbol or
  sequence type declaration.
- **No format marker.** There is no `#NEXUS`, schema or version line; the
  layout has to be inferred from the padded columns and `#` separators.
- **Biopython support.** In current Biopython master the `Bio.AlignIO`
  format table lists `clustal`, `emboss`, `fasta`, `ig`, `msf`, `nexus`,
  `phylip`, `phylip-sequential`, `phylip-relaxed`, `stockholm` and others,
  but no `saf` entry; the repository contains only `Tests/Saf/saf1.txt`.
  Do not assume `AlignIO.read(..., "saf")` exists in your installed
  version.

## Sources

- [Biopython `Tests/Saf`](https://github.com/biopython/biopython/tree/master/Tests/Saf):
  the directory containing the only sample, [saf1.txt](https://github.com/biopython/biopython/blob/master/Tests/Saf/saf1.txt).
- [Biopython `Bio.AlignIO` documentation](https://biopython.org/docs/latest/api/Bio.AlignIO.html)
  and [format table source](https://github.com/biopython/biopython/blob/master/Bio/AlignIO/__init__.py):
  the list of supported alignment formats, which does not include SAF in
  current master.
- No separate SAF specification was found; the format description above is
  derived from the bytes and columns of `saf1.txt`.
