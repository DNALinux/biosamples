# Wiggle

Wiggle (WIG) encodes continuous-value tracks: `fixedStep`/`variableStep` blocks of
per-position values introduced with the UCSC genome browser in 2002. Largely superseded by
BigWig (which was built to hold the very same data but indexed and binary), it is still
produced by some pipelines and needed as the input of `wigToBigWig`.

**Files here (3):**

```text
README.md                                                         1.0 KB
dm3_var_sample.wig                                              218.0 KB
test_fixedStep.wig                                                0.2 KB
```

**Where they come from:** `test_fixedStep.wig` (small fixedStep example) and the multi-chromosome Drosophila dataset `dm3_var_sample.wig` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** Matching BigWig conversions are in `bigwig/`; IGV TDF versions in `tdf/`. Informal spec: [UCSC WIG page](https://genome.ucsc.edu/goldenPath/help/wiggle.html).
