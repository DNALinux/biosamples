# CRAM

CRAM is a reference-based, column-oriented compression of alignments, developed at
the Sanger / EBI (Markus Fritz, Vadim Zalunin, Chris Saunders) with spec versions 3.0
(2014) and 3.1 (2021). Compared with BAM it shrinks alignments 2–5× further by encoding
only differences against a reference genome, and it is fully lossless or lossy by choice.
Produced and consumed by `samtools view -C`, htsjdk, and adopted by GA4GH/IGV. Indexes
(`.crai`) live beside the files here.

**Files here (6):**

```text
README.md                                                         1.3 KB
auxf.values_java.cram                                             5.0 KB
ce.5b_java.cram                                                   6.6 KB
range.cram                                                       10.9 KB
range.cram.crai                                                   0.1 KB
test_input_1_a.cram                                               3.1 KB
```

**Where they come from:** `range.cram`/`range.cram.crai` from [htslib](https://github.com/samtools/htslib/tree/develop/test); `test_input_1_a.cram` from [samtools test data](https://github.com/samtools/samtools/tree/develop/test/dat); HTSJDK-generated CRAMs (`auxf.values_java.cram`, `ce.5b_java.cram`) also from htslib tests.

**Reference files:** `range.cram.crai` is the CRAM index. Spec: [CRAM v3](https://samtools.github.io/hts-specs/CRAMv3.pdf).
