# 10x Genomics Matrix Market

The 10x CellRanger matrix trio — MatrixMarket `matrix.mtx`
plus `barcodes.tsv` and `genes.tsv` — has been the de facto single-cell RNA-seq exchange
since Cell Ranger (2017). scanpy `read_10x_mtx`, Seurat, Cell Ranger reanalysis tools and
anndata all consume it.

**Files here (4):**

```text
README.md                                                         0.9 KB
barcodes.tsv                                                     44.8 KB
genes.tsv                                                       797.8 KB
matrix.mtx                                                      26.87 MB
```

**Where they come from:** PBMC3k filtered gene-barcode matrix from [10x Genomics sample data](https://cf.10xgenomics.com/samples/cell-exp/1.1.0/pbmc3k/pbmc3k_filtered_gene_bc_matrices.tar.gz).

**Reference files:** `genes.tsv` and `barcodes.tsv` are the feature and cell-identifier companions required by the MatrixMarket body; that trio is the reference set.
