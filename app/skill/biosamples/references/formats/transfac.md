# TRANSFAC motif

The TRANSFAC flat-text motif format (BIOBASE, 1990s) is the other classic TF-binding
site file style: `P` line with A/C/G/T frequencies. Read by Bio.motifs (TRANSFAC parser),
MEME suite converters and RSAT.

**Files here (2):**

```text
MA0056.1.transfac                                                 0.2 KB
README.md                                                         3.6 KB
```

**Where they come from:** `MA0056.1.transfac` from [Biopython Tests/motifs](https://github.com/biopython/biopython/tree/master/Tests/motifs).

**Reference files:** Format reference: TRANSFAC format description in the JASPAR/Biopython docs.

## The format, tagged fields and matrix

A TRANSFAC matrix file is flat text with two-letter tags at the start of lines.
`XX` lines separate blocks, and `//` ends the entry. The whole of
`MA0056.1.transfac` is short enough to show:

```text
AC MA0056.1
XX
ID MZF1
XX
DE MA0056.1 MZF1 ; From JASPAR 2018
PO	A	C	G	T
01	3.0	5.0	4.0	8.0
02	0.0	0.0	19.0	1.0
03	2.0	0.0	18.0	0.0
04	0.0	0.0	19.0	1.0
05	0.0	0.0	20.0	0.0
06	18.0	0.0	2.0	0.0
XX
//
```

`AC` is the accession (`MA0056.1`), `ID` is the factor name (`MZF1`), and `DE`
is the description and provenance (`From JASPAR 2018`). `XX` lines are block
separators. The `PO` line starts the frequency matrix and names the four bases
in order: A, C, G and T. The six rows are labelled `01` to `06`, one per motif
position. This file separates the fields with tab characters, and each row sums
to 20.0 (for example 3.0 + 5.0 + 4.0 + 8.0 = 20.0 in row `01` and
0.0 + 0.0 + 19.0 + 1.0 = 20.0 in row `02`). The file ends with `XX` and `//`.

### Things a reader must cope with

- **`PO` is the matrix tag here.** The tag in this file is `PO` (P followed by
  the letter O), not `P0`. Biopython's TRANSFAC parser accepts both and comments
  that old TRANSFAC files use `PO` instead of `P0`.
- **Spacing can trip a strict parser.** The tagged lines here use a single space
  between tag and value (`AC MA0056.1`), and the matrix rows use tabs.
  Biopython's `Bio.motifs.transfac.read` defaults to `strict=True` and
  requires two spaces between the tag and value columns; this file therefore
  needs `strict=False` (or reformatting) with that API. A parser that splits on
  the first whitespace run is more forgiving.
- **Rows are positions, columns are bases.** The matrix is six positions by
  four bases, with rows numbered consecutively from `01`; the base order is
  given by the `PO` line, not by a fixed file position. Do not transpose the
  matrix or assume four rows.
- **Counts, not fractions.** Each row sums to 20.0, so a row can be read as
  counts over 20 sites; dividing by each row's total gives frequencies. Values
  carry a decimal point (`3.0`, `0.0`), so a parser should read floats rather
  than integers.
- **`XX` and `//`.** `XX` lines carry no key or value and should be skipped or
  used as separators, not stored as motif fields. `//` terminates the record;
  it is not a comment character for the rest of the file.

## Sources

- [Biopython, `Bio.motifs.transfac`](https://biopython.org/docs/latest/api/Bio.motifs.transfac.html):
  the TRANSFAC motif parser, the two-letter field names, and the `P0`/`PO`
  compatibility note.
- [Biopython motif tutorial](https://biopython.org/docs/latest/Tutorial/chapter_motifs.html):
  examples of reading TRANSFAC and other motif formats with `Bio.motifs`.
- [TRANSFAC database](https://genexplain.com/transfac/): the TRANSFAC database
  site.
- [JASPAR FAQ](https://jaspar.genereg.net/faq/): the source named in the `DE`
  line (`From JASPAR 2018`).
- [Biopython Tests/motifs](https://github.com/biopython/biopython/tree/master/Tests/motifs):
  the source of `MA0056.1.transfac`.
