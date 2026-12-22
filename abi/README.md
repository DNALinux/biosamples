# ABIF chromatograms

ABIF (Applied Biosystems Inc. Format) is the binary container for Sanger capillary
sequencing traces: peak intensity arrays, sample metadata and the sequence string;
replaced the older proprietary trace formats from 1996 on. The related `.fsa` variant is
the same container in fragment-analysis/GeneMapper use. Read by Chromas/FinchTV, SeqTrace,
phred, and Biopython's `SeqIO` ABI parser.

**Files here (6):**

```text
310.ab1                                                         216.9 KB
3100.ab1                                                        204.3 KB
3730.ab1                                                        293.0 KB
README.md                                                         1.1 KB
fake.ab1                                                          0.0 KB
test.fsa                                                         76.3 KB
```

**Where they come from:** Ten `.ab1` traces (310, 3100, 3730 instruments) plus `test.fsa` from [Biopython Tests/Abi](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file; the [ABIF v4 spec](https://www.appliedbiosystems.com/) is a vendor PDF.
