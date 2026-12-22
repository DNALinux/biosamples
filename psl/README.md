# PSL / PSLX

PSL (Pattern Space Layout) is the output format of Jim Kent's BLAT and of the UCSC
pairwise alignment pipeline: 21 tabular fields including block sizes and starting offsets
in the query and target ('psLayout format', 2002). Its PSLX extension appends the aligned
query/target sequence blocks. Used by BLAT/pslCheck, cross-chain pipelines, and the
`bigPsl` track type.

**Files here (5):**

```text
README.md                                                         1.1 KB
dna_rna.psl                                                       1.0 KB
mirna.pslx                                                        0.8 KB
psl_34_001.psl                                                    2.4 KB
pslx_34_002.pslx                                                  0.4 KB
```

**Where they come from:** `psl_34_001.psl`, `dna_rna.psl`, PSLX variants from [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** A bigPsl binary version of this schema is in `bigbed/psl_34_001.psl.bb`-style files… formal layout: UCSC [BLAT spec](https://genome.ucsc.edu/goldenPath/help/blatSpec.html) and `psLayout` documentation.
