# mz5

mz5 is an HDF5-based mass-spectrometry data format from the PSI-era 'mz5'
working group (2011), a compact binary alternative to mzML supported by ProteoWizard.

**Files here (2):**

```text
README.md                                                         5.3 KB
tiny.pwiz.1.1.mz5                                                58.4 KB
```

**Where they come from:** `tiny.pwiz.1.1.mzML` converted by ProteoWizard's example_data set (from [pwiz](https://github.com/ProteoWizard/pwiz/tree/master/example_data)).

**Reference files:** Format reference: pwiz mz5 documentation.

## The format, HDF5 datasets

`tiny.pwiz.1.1.mz5` is an HDF5 file, so it starts with the HDF5 signature
and a version 0 superblock. The first 64 bytes are:

```text
00000000: 8948 4446 0d0a 1a0a 0000 0000 0008 0800  .HDF............
00000010: 0400 1000 0000 0000 0000 0000 0000 0000  ................
00000020: ffff ffff ffff ffff c1e9 0000 0000 0000  ................
00000030: ffff ffff ffff ffff 0000 0000 0000 0000  ................
```

The first eight bytes are the HDF5 magic `\x89HDF\r\n\x1a\n`. Bytes `0x0d`
and `0x0e` are 8 (eight-byte offsets and lengths). The end-of-file address
at `0x28` is
`0x000000000000e9c1`, or 59841, which is exactly the file size. At top level
the file has 25 datasets; the ones that carry the run are:

| Dataset | Shape, type | Contents in this file |
|---|---|---|
| `FileInformation` | 1 row, compound | `majorVersion=0`, `minorVersion=10`, `didFiltering=0`, `deltaMZ=1`, `translateInten=1` |
| `Run` | 1 row, compound | id `Experiment 1`, time `2007-06-27T15:23:45.00035` |
| `ControlledVocabulary` | 2 rows | PSI-MS 4.1.232 and UO `releases/2026-01-16` |
| `CVReference` | 61 rows | names, prefixes and numeric accessions |
| `CVParam` | 104 rows | value, `cvRefID`, `uRefID` |
| `UserParam` | 2 rows | `example = spectrum with no data`, `alternate source file = ...` |
| `SpectrumMetaData` | 4 rows, compound | id, spotID, params, scanList, precursors, products, references |
| `SpectrumIndex` | 4 x uint32 | `[15, 25, 25, 40]` |
| `SpectrumMZ` | 40 x float64 | delta-encoded m/z values |
| `SpectrumIntensity` | 40 x float32 | intensities |
| `SpectrumListBinaryData` | 4 rows, compound | CV ranges and data-processing references per spectrum |
| `ChromatogramIndex` | 2 x uint32 | two chromatograms |
| `ChomatogramTime` | 25 x float64 | time array (dataset name has this spelling) |
| `ChromatogramIntensity` | 25 x float32 | intensity array |

The four spectra correspond to the same four IDs as in
`tiny.pwiz.1.1.mzML`: `scan=19`, `scan=20`, `scan=21` and
`sample=1 period=1 cycle=22 experiment=1`. `SpectrumIndex` is cumulative:
`[15, 25, 25, 40]` gives lengths 15, 10, 0 and 15.

**Delta-encoded m/z.** `FileInformation` records `deltaMZ=1`, and the stored
m/z values are differences rather than absolute values. The first 20 values
of `SpectrumMZ` are:

```text
[0.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0,
 1.0, 0.0, 2.0, 2.0, 2.0, 2.0]
```

Taking a running sum gives `0, 1, 2, ..., 14` for the first 15 values and
`0, 2, 4, ...` for the next 10, which are exactly the m/z arrays of the
first two spectra in `tiny.pwiz.1.1.mzML`. `SpectrumIntensity` starts
`[15.0, 14.0, 13.0, 12.0, 11.0, ...]`, also matching the mzML intensities.
The file also sets `translateInten=1` in `FileInformation`.

The big arrays are chunked and gzip-compressed with byte shuffling:
`SpectrumMZ` uses chunks of 5000 with shuffle and gzip, `SpectrumIntensity`
and `SpectrumMetaData` also use chunks and gzip, and `SpectrumIndex` has
chunks of 4 with shuffle and gzip. `ChromatogramIndex` is uncompressed.

CV metadata is not written as strings on each object. Instead, compound
rows hold `cvstart`, `cvend`, `usrstart`, `usrend`, `refstart` and `refend`
ranges into `CVParam`, `UserParam` and `RefParam`, and `CVParam` holds
numeric reference IDs into `CVReference`.

### Things a reader must cope with

- **HDF5, not text.** The file needs an HDF5 library. The signature and
  superblock are standard HDF5; the mz5 schema is the compound datasets and
  CV tables on top.
- **Delta-encoded m/z.** `SpectrumMZ` is not an absolute m/z list when
  `deltaMZ=1`. Sum the values in order per spectrum using the lengths from
  `SpectrumIndex`.
- **Split arrays and offset tables.** Each spectrum's m/z and intensity
  arrays are stored in shared datasets, not inside the metadata row.
  `SpectrumMetaData` and `SpectrumListBinaryData` only carry CV ranges and
  references; `SpectrumIndex` gives the slice endpoints.
- **CV indirection.** Parameters are numeric ranges into `CVParam` and
  `UserParam`, with names and accessions in `CVReference`. They cannot be
  read without resolving those tables.
- **Name spelling.** The time dataset is called `ChomatogramTime` (without
  the second `r`), while the related datasets use `Chromatogram...`.

## Sources

- [ProteoWizard pwiz](https://github.com/ProteoWizard/pwiz) and its
  [example_data](https://github.com/ProteoWizard/pwiz/tree/master/example_data):
  the converter and the source of `tiny.pwiz.1.1.mz5`.
- [The HDF5 file format](https://www.hdfgroup.org/solutions/hdf5/): the
  container, superblock and chunked gzip storage used by mz5.
- [PSI mass spectrometry](https://www.psidev.info/groups/mass-spectrometry):
  the working group and the PSI-MS controlled vocabulary referenced by the
  file.
