# 10x Genomics Matrix Market

The 10x CellRanger matrix trio — MatrixMarket `matrix.mtx`
plus `barcodes.tsv` and `genes.tsv` — has been the de facto single-cell RNA-seq exchange
since Cell Ranger (2017). scanpy `read_10x_mtx`, Seurat, Cell Ranger reanalysis tools and
anndata all consume it.

**Files here (4):**

```text
README.md                                                         4.5 KB
barcodes.tsv                                                     44.8 KB
genes.tsv                                                       797.8 KB
matrix.mtx                                                      26.87 MB
```

**Where they come from:** PBMC3k filtered gene-barcode matrix from [10x Genomics sample data](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz).

**Reference files:** `genes.tsv` and `barcodes.tsv` are the feature and cell-identifier companions required by the MatrixMarket body; that trio is the reference set.

## The format, the trio

The trio is one sparse matrix in Matrix Market coordinate text plus two one-column
identifier files. `matrix.mtx` is plain ASCII, not compressed, 28,179,564 bytes and
2,286,887 lines. Its header and first entries:

```text
%%MatrixMarket matrix coordinate real general
%
32738 2700 2286884
32709 1 4
32707 1 1
32706 1 10
```

The first line is the Matrix Market header: object `matrix`, format `coordinate`,
field `real`, symmetry `general`. The `%` line is a comment, allowed anywhere before
the data. The size line gives 32,738 rows, 2,700 columns and 2,286,884 stored entries;
exactly 2,286,884 data lines follow. Each data line is `row column value`, with row and
column indices starting at 1, as the Matrix Market specification requires. Here rows
are genes and columns are cell barcodes: 32,738 rows matches the 32,738 lines of
`genes.tsv`, and 2,700 columns matches the 2,700 barcodes in `barcodes.tsv`. To obtain
a cells-by-genes matrix, a reader must transpose it.

The entries are stored column by column. Columns appear in ascending order 1 to 2,700,
and within each column rows appear in strictly descending order, starting from the
highest gene index. Column 1 has 781 entries beginning at row 32709 and ending at row
71; column 2,700 has 725 entries. Only 16,635 of the 32,738 rows have any stored
entry. Values are integer counts from 1 to 2,286,884 even though the field is declared
`real`.

`genes.tsv` has no header and one gene per line, two tab-separated fields:

```text
ENSG00000243485	MIR1302-10
ENSG00000237613	FAM138A
ENSG00000186092	OR4F5
```

All 32,738 first fields start with `ENSG` and are unique; the second field is the gene
symbol, and only 32,643 symbols are unique, so a symbol such as `U1` or `PNRC2` is not
a key. `barcodes.tsv` has no header, 2,700 unique lines, each 16 characters and ending
in `-1`, such as `AAACATACAACCAC-1`.

### Things a reader must cope with

- **Orientation.** The matrix is genes by cells, while single-cell objects usually
  store cells by genes. Loading it without transposing gives 32,738 "cells" and 2,700
  "genes".
- **1-based indices.** Matrix Market counts from 1; 0-based array code must subtract
  1. The last valid row is 32,738 and the last valid column is 2,700.
- **Declared real, stored integer.** The field token is `real`, but every value in
  this file is an integer count; parsing as float then casting is safe for these
  values, while assuming fractional measurements would be wrong.
- **No gzip and no header in the identifiers.** The files are uncompressed text, and
  `genes.tsv` and `barcodes.tsv` have no column names. `genes.tsv` here has two columns
  (identifier and symbol); it carries no feature-type column, so a reader must not
  assume one exists.
- **Non-unique symbols.** Joining on gene symbols will duplicate rows: 91 symbols
  occur more than once, accounting for 95 extra occurrences; join on Ensembl
  identifiers instead.
- **Column order is explicit but unusual.** It is not a plain sorted coordinate file:
  columns ascend while rows descend inside each column. Code that assumes lexicographic
  `(row, column)` order may still need to sort or use the indices directly.

## Sources

- [Matrix Market: File Formats](https://math.nist.gov/MatrixMarket/formats.html): the
  header line, comment lines, coordinate format and 1-based indexing.
- [10x Genomics PBMC3k sample data](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz):
  origin of the trio.
- [AnnData documentation](https://anndata.readthedocs.io/en/latest/): reading 10x
  Matrix Market directories, including orientation.
