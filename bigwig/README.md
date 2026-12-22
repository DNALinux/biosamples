# BigWig

BigWig (Kent et al., 2010, Bioinformatics/Oxford; 'bigWig and bigBed: enabling
browsing of large distributed datasets') packs Wiggle/bedGraph data into an indexed binary
B-tree allowing random access and summarised display at any zoom level. Standard for RNA
and ChIP coverage in the UCSC genome browser, IGV and deepTools; produced by
`bedGraphToBigWig`/`wigToBigWig`.

**Files here (4):**

```text
ENCFF000ARZ.chr1.bw                                             149.1 KB
README.md                                                         1.0 KB
dummy_var_sample.bigwig                                         153.3 KB
test_fixedStep.bigwig                                            18.5 KB
```

**Where they come from:** `dummy_var_sample.bigwig`, `test_fixedStep.bigwig` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data); ENCODE signal file `ENCFF000ARZ.chr1.bw` also from IGV testdata.

**Reference files:** The wiggle/bedGraph sources of some of these files are in `wig/` and `bedgraph/`. Spec: [BigWig description](https://samtools.github.io/hts-specs/) and Kent 2010 paper.
