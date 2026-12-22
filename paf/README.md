# PAF

PAF (Pairwise Mapping Format, Heng Li, 2017) is minimap2's tab-delimited alignment
output ('query name, length, start, end, strand, target…, cigar:Z:CG') — the lightweight
interchange for long-read genome/assembly alignments, consumed by miniasm, paftools,
quast, ragtag and pyfaidx-style tools.

**Files here (2):**

```text
README.md                                                         0.6 KB
sample.paf                                                       37.1 KB
```

**Where they come from:** `sample.paf` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** Spec: the [PAF format section](https://github.com/lh3/minimap2#paf) of the minimap2 README.
