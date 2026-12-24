# mzMLb

mzMLb (2019, Sanderson et al.) wraps mzML spectra in HDF5 for random-access
performance on petabyte-scale MS data; an optional PSI-endorsed representation
recommended for very large raw repositories.

**Files here (2):**

```text
README.md                                                         5.5 KB
tiny.pwiz.1.1.mzMLb                                              39.3 KB
```

**Where they come from:** `tiny.pwiz.1.1.mzMLb` from [ProteoWizard example data](https://github.com/ProteoWizard/pwiz/tree/master/example_data).

**Reference files:** Format reference: the mzMLb paper (Journal of Proteomics & Bioinformatics, 2019).

## The format, XML plus HDF5

`tiny.pwiz.1.1.mzMLb` is an HDF5 file with the same HDF5 signature as mz5:

```text
00000000: 8948 4446 0d0a 1a0a 0000 0000 0008 0800  .HDF............
00000010: 0400 1000 0000 0000 0000 0000 0000 0000  ................
00000020: ffff ffff ffff ffff 349d 0000 0000 0000  ................
00000030: ffff ffff ffff ffff 0000 0000 0000 0000  ................
```

The end-of-file address at `0x28` is `0x0000000000009d34`, or 40244,
which is the size of this file. Unlike mz5, mzMLb keeps a complete mzML
document and stores only the binary arrays in HDF5. The file has ten
top-level datasets:

| Dataset | Shape, type | Contents |
|---|---|---|
| `mzML` | 26699 x int8 | UTF-8 XML document, attribute `version` = `mzMLb 1.0` |
| `spectrum_MS_1000514_double` | 40 x float64 | all spectra's m/z values |
| `spectrum_MS_1000515_float` | 40 x float32 | all spectra's intensity values |
| `chromatogram_MS_1000595_double` | 25 x float64 | chromatogram time values |
| `chromatogram_MS_1000515_float` | 25 x float32 | chromatogram intensity values |
| `mzML_spectrumIndex` | 5 x int64 | byte offsets into the XML: `[7324, 11042, 16272, 18363, 22154]` |
| `mzML_spectrumIndex_idRef` | 64 x int8 | `scan=19\0scan=20\0scan=21\0sample=1 period=1 cycle=22 experiment=1\0` |
| `mzML_spectrumIndex_spotID` | 19 x int8 | `A1,42x42,4242x4242\0` |
| `mzML_chromatogramIndex` | 3 x int64 | `[22259, 24119, 26662]` |
| `mzML_chromatogramIndex_idRef` | 8 x int8 | `tic\0sic\0` |

The XML dataset starts with the usual mzML declaration and namespace. The
first spectrum is still marked `id="scan=19" defaultArrayLength="15"`, but
its `<binaryDataArray>` elements contain no base64 data. They point to the
HDF5 datasets with CV terms:

```xml
<binaryDataArray encodedLength="0" dataProcessingRef="...">
  <cvParam cvRef="MS" accession="MS:1000523" name="64-bit float" value=""/>
  <cvParam cvRef="MS" accession="MS:1000574" name="zlib compression" value=""/>
  <cvParam cvRef="MS" accession="MS:1002841" name="external HDF5 dataset"
           value="spectrum_MS_1000514_double"/>
  <cvParam cvRef="MS" accession="MS:1002843" name="external array length" value="15"/>
  <cvParam cvRef="MS" accession="MS:1002842" name="external offset" value="0"/>
  <cvParam cvRef="MS" accession="MS:1000514" name="m/z array" .../>
  <binary/>
</binaryDataArray>
```

The four spectra have array lengths 15, 10, 0 and 15. Their offsets into
the shared datasets are 0, 15, 25 and 25. The 40 values of
`spectrum_MS_1000514_double` are therefore the concatenated m/z arrays, and
it starts `0.0, 1.0, 2.0, ..., 14.0` before the second spectrum's
`0.0, 2.0, 4.0, ...`. The intensity dataset starts `15.0, 14.0, 13.0, ...`.

The two chromatograms account for the 25 values in each chromatogram
dataset; their IDs, `tic` and `sic`, are in
`mzML_chromatogramIndex_idRef`. The spectrum and chromatogram index datasets
hold byte offsets into the `mzML` XML dataset, not element indices.

All datasets are gzip-compressed and have Fletcher32 checksums. The numeric
arrays and index datasets also use byte shuffling; the XML and ID-reference
datasets do not. Chunk sizes are large (131072 in `mzML_spectrumIndex` and
in the double arrays, 262144 in the float arrays, 1048576 in the text
datasets).

### Things a reader must cope with

- **Two containers in one.** The metadata is XML inside the `mzML` dataset,
  while the numeric arrays are separate HDF5 datasets. Reading only the XML
  gives empty `<binary/>` elements; reading only the HDF5 datasets gives no
  metadata.
- **Empty `<binary/>` with external CV terms.** The array location, length
  and offset are in `MS:1002841`, `MS:1002843` and `MS:1002842` attributes.
  `encodedLength` is `0`, and the XML still declares `MS:1000574` zlib
  compression even though the actual compression is HDF5 gzip.
- **Concatenated arrays and offsets.** `spectrum_MS_1000514_double` and
  `spectrum_MS_1000515_float` are shared by all spectra. Each spectrum
  carries its own `external offset` and `external array length`.
- **Index semantics differ.** `mzML_spectrumIndex` and
  `mzML_chromatogramIndex` are byte offsets into the XML text;
  `mzML_spectrumIndex_idRef` and `mzML_chromatogramIndex_idRef` are
  null-delimited UTF-8 ID strings packed into int8 datasets.
- **Dataset names encode the vocabulary.** Names such as
  `spectrum_MS_1000514_double` combine a CV accession with the stored type;
  do not assume the type suffix matches every producer without checking the
  XML's numeric-type CV term.

## Sources

- [ProteoWizard example data](https://github.com/ProteoWizard/pwiz/tree/master/example_data):
  source of `tiny.pwiz.1.1.mzMLb` and the pwiz implementation that writes
  it.
- [HUPO-PSI mzML](https://www.psidev.info/mzml): the XML format that mzMLb
  embeds, including the PSI-MS CV terms used for the external arrays.
- [The HDF5 file format](https://www.hdfgroup.org/solutions/hdf5/): the
  container and the gzip, shuffle and Fletcher32 filters visible in the
  datasets.
