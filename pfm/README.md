# PFM / JASPAR

Position frequency matrix files (the JASPAR `.pfm` style since 2004) tabulate, per
column, the observed base at each position of a transcription-factor binding motif. Used
by MEME/FIMO, RSAT, TFBS scoring and Bio.motifs.

**Files here (3):**

```text
README.md                                                         3.8 KB
REB1.pfm                                                          0.1 KB
SRF.pfm                                                           0.1 KB
```

**Where they come from:** `REB1.pfm`, `SRF.pfm` from [Biopython Tests/motifs](https://github.com/biopython/biopython/tree/master/Tests/motifs).

**Reference files:** Format reference: [JASPAR format documentation](https://jaspar.genereg.net/faq/).

## The format, count matrix

Each `.pfm` file is just a matrix: four rows of whitespace-separated numbers
and one column per position of the motif. There is no header, no motif name and
no row labels. The convention, and the order assumed by JASPAR and by
Biopython's JASPAR `.pfm` reader, is A, C, G, T for the four rows. `REB1.pfm`
is 4 rows by 9 columns:

```text
30   0   0 100   0   0   0   0  15
10   0   0   0 100 100 100   0  15
50   0   0   0   0   0   0  60  55
10 100 100   0   0   0   0  40  15
```

Every column sums to 100: the first column is 30 + 10 + 50 + 10 = 100 and the
second is 0 + 0 + 0 + 100 = 100. `SRF.pfm` is 4 rows by 12 columns:

```text
 2  9  0  1 32  3 46  1 43 15  2  2
 1 33 45 45  1  1  0  0  0  1  0  1
39  2  1  0  0  0  0  0  0  0 44 43
 4  2  0  0 13 42  0 45  3 30  0  0
```

Here every column sums to 46 (for example 2 + 1 + 39 + 4 = 46 in the first
column). The values are raw counts, not fractions or percentages, and the total
differs between the two files: 100 sites per column in `REB1.pfm` and 46 in
`SRF.pfm`. A position weight matrix is obtained by dividing each column by its
column total.

### Things a reader must cope with

- **No labels at all.** Nothing in the file states that the rows are A, C, G, T
  or that the columns are positions; those meanings come from the file format
  convention and the filename. Reordering the rows or transposing the matrix
  produces a different motif.
- **Column totals differ.** `REB1.pfm` columns sum to 100 while `SRF.pfm`
  columns sum to 46. Treating the numbers as already normalised probabilities
  will mis-score a motif from one of the files; divide by each column's sum.
- **Whitespace padding and a trailing blank line.** Numbers are padded with
  spaces (some single-digit, some three-digit), so split on whitespace rather
  than fixed columns. `REB1.pfm` ends with a blank fifth line, after the four
  matrix rows; skip blank lines if iterating over the file.
- **Order is row-major by base.** The four rows are bases and the columns are
  motif positions, so the matrix shape is 4 x N. `REB1.pfm` is 4 x 9 and
  `SRF.pfm` is 4 x 12; a parser that assumes N rows and 4 columns will fail on
  these files.
- **No metadata.** Motif identifiers (`REB1`, `SRF`) and any accession numbers
  are not present in the files; they come from the filenames or from the
  source database.

## Sources

- [JASPAR documentation](https://jaspar.elixir.no/docs/): JASPAR's description
  of position frequency matrices (PFMs).
- [JASPAR FAQ](https://jaspar.genereg.net/faq/): the format and PFM questions
  for the JASPAR database.
- [Biopython, `Bio.motifs.jaspar`](https://biopython.org/docs/latest/api/Bio.motifs.jaspar.html):
  the JASPAR `.pfm` reader, including the A/C/G/T row order and the `pfm`
  format option.
- [Biopython motif tutorial](https://biopython.org/docs/latest/Tutorial/chapter_motifs.html):
  examples of reading JASPAR and other motif formats with `Bio.motifs`.
- [Biopython Tests/motifs](https://github.com/biopython/biopython/tree/master/Tests/motifs):
  the source of `REB1.pfm` and `SRF.pfm`.
