# Affymetrix CEL

CEL files (Affy, since the 1990s) store per-probe cell intensities: version-3 CELs
are plain ASCII, version-4 are binary; Bioconductor's `affy`/`oligo`/`limma` and Genomic
Ranges tools compute expression over them. `GSM188012.CEL` is a public GEO array, the
smaller v3/v4 examples show both headers.

**Files here (2):**

```text
GSM188012.CEL                                                   11.68 MB
README.md                                                         0.7 KB
```

**Where they come from:** `GSM188012.CEL` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); v3/v4 examples from [Biopython Tests/Affy](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file. Format: the [Affymetrix CEL spec](https://affymetrix.com/).
