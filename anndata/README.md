# AnnData (h5ad / zarr)

AnnData is the scverse single-cell container: an HDF5 file (`.h5ad`) or zarr store
holding an expression matrix plus per-cell and per-gene annotations and embeddings.
Defined by the scverse project (Virshup et al., 2021–) and written/read by scanpy, squidpy,
mudata, muon, scVI.

**Files here (3):**

```text
README.md                                                         0.7 KB
adata.h5ad                                                       16.0 KB
adata.zarr.zip                                                    6.4 KB
```

**Where they come from:** Small AnnData archives from [scverse/anndata tests](https://github.com/scverse/anndata/tree/main/tests/data).

**Reference files:** `adata.zarr.zip` here pairs with the h5ad — the zarr form of the same object; the zarr spec underlies the storage.
