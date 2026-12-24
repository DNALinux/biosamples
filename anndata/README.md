# AnnData (h5ad / zarr)

AnnData is the scverse single-cell container: an HDF5 file (`.h5ad`) or zarr store
holding an expression matrix plus per-cell and per-gene annotations and embeddings.
Defined by the scverse project (Virshup et al., 2021–) and written/read by scanpy, squidpy,
mudata, muon, scVI.

**Files here (3):**

```text
README.md                                                         5.7 KB
adata.h5ad                                                       16.0 KB
adata.zarr.zip                                                    6.4 KB
```

**Where they come from:** Small AnnData archives from [scverse/anndata tests](https://github.com/scverse/anndata/tree/main/tests/data).

**Reference files:** `adata.zarr.zip` here pairs with the h5ad — the zarr form of the same object; the zarr spec underlies the storage.

## The format, HDF5 and zarr

An AnnData object has one matrix of observations by variables plus aligned tables and
maps. The `adata.h5ad` file here is an HDF5 file, evidenced by the 8-byte HDF5
signature:

```text
00000000: 8948 4446 0d0a 1a0a 0000 0000 0008 0800  .HDF............
00000010: 0400 1000 0000 0000 0000 0000 0000 0000  ................
```

Opening it with `h5py` shows root groups `layers`, `obs`, `obsm`, `obsp`, `uns`,
`var`, `varm` and `varp`; there is no `X` dataset in this small fixture. The only
datasets are `obs/_index` (shape 10) and `var/_index` (shape 20), both variable-length
byte strings:

```text
GRP  obs  attrs: _index='_index', column-order=[], encoding-type='dataframe',
                 encoding-version='0.2.0'
DS   obs/_index  (10,) object  attrs: encoding-type='string-array',
                 encoding-version='0.2.0'
     values: b'0' b'1' b'2' ... b'9'
GRP  var  attrs: _index='_index', column-order=[], encoding-type='dataframe',
                 encoding-version='0.2.0'
DS   var/_index  (20,) object  attrs: encoding-type='string-array',
                 encoding-version='0.2.0'
     values: b'0' b'1' ... b'19'
```

The root attributes are `encoding-type='anndata'` and `encoding-version='0.1.0'`.
Each empty group (`layers`, `obsm`, `obsp`, `uns`, `varm`, `varp`) has
`encoding-type='dict'` and `encoding-version='0.1.0'`. In this file the datasets are
uncompressed and contiguous: no chunking and no filters. Default string indexing (`0`
to `9`, `0` to `19`) and empty `column-order` attributes mean no observations or
variables have named columns.

`adata.zarr.zip` is a ZIP archive of the zarr v2 directory layout for the same kind of
object. All 39 entries are stored uncompressed. The metadata is JSON in `.zgroup`,
`.zattrs`, and per-array `.zarray` files; array data lives in numbered chunk files:

```text
.zgroup                 {"zarr_format": 2}
.zattrs                 {"encoding-type": "anndata", "encoding-version": "0.1.0"}
obs/.zattrs             {"_index": "_index", "column-order": [],
                         "encoding-type": "dataframe", "encoding-version": "0.2.0"}
obs/_index/.zarray      shape [10], chunks [10], dtype "|O", filters
                        [{"id": "vlen-utf8"}], compressor blosc/lz4
obs/_index/0            binary chunk
var/_index/.zarray      shape [20], chunks [20], dtype "|O", same filter and compressor
var/_index/0            binary chunk
```

The metadata groups `obsm`, `varm`, `obsp`, `varp`, `layers` and `uns` exist as
`.zgroup` directories with `encoding-type='dict'`; like the h5ad, the archive contains
no `X`, no annotations besides the default index, and no embeddings.

### Things a reader must cope with

- **HDF5 or zarr, not one file format.** `.h5ad` is binary HDF5; zarr is a directory
  tree of JSON metadata and binary chunks. The zip here is that directory tree packed
  into one archive; it must be unpacked or read through a zip-aware zarr store.
- **The zarr version is v2.** `.zgroup` says `zarr_format` 2 and arrays use `.zarray`
  and `vlen-utf8` filters. Zarr v3 uses different metadata names.
- **Variable-length strings.** Both the HDF5 index datasets (h5py dtype `object`) and
  zarr index arrays (`dtype "|O"` with `vlen-utf8`) encode strings as variable-length
  values, not fixed-width Unicode arrays.
- **Encoding versions are part of the data model.** `anndata` 0.1.0, `dict` 0.1.0,
  `string-array` 0.2.0 and `dataframe` 0.2.0 appear as attributes; a reader must
  interpret them according to the AnnData on-disk specification.
- **Duplicate zip entries.** `adata.zarr.zip` has 39 entries but only 24 distinct
  names: `.zattrs` appears twice, `obs/.zattrs` and `var/.zattrs` four times each, and
  several others twice. Later copies add `encoding-type` and `encoding-version`.
  Python's `zipfile.read(name)` returns the last entry for a name; an extractor that
  keeps the first would recover older metadata. This is a property of this archive,
  not of zarr.
- **No matrix in either copy.** Both files here are structural fixtures with empty
  groups and 10 by 20 default indices; there is no expression matrix `X` to compute on.

## Sources

- [AnnData documentation](https://anndata.readthedocs.io/en/latest/): the AnnData
  object model, h5ad layout and zarr storage.
- [Virshup et al., The scverse project provides a computational ecosystem for single-cell omics data analysis](https://doi.org/10.1101/2021.12.16.473007):
  background on AnnData and scverse.
- [HDF5 File Format Specification](https://support.hdfgroup.org/documentation/hdf5/latest/_f_m_t3.html):
  HDF5 file structure and dataset storage.
- [h5py documentation](https://docs.h5py.org/en/latest/): reading and writing HDF5
  groups, attributes and variable-length strings.
- [Zarr v2 specification](https://zarr-specs.readthedocs.io/en/latest/v2/v2.0.html):
  `.zgroup`, `.zattrs`, `.zarray`, chunk files and filters.
- [scverse/anndata test data](https://github.com/scverse/anndata/tree/main/tests/data):
  origin of the archives.
