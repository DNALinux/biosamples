# UCSC 2bit

.2bit is Jim Kent's nibble-packed binary genome format (2003): 4 bases per byte with
optional N masking, plus a header table for random access. It underlies UCSC's liftOver
chain data, the 'bigZips' downloads and pyfaidx/Biopython's TwoBit reader — 25% of the
storage of plain sequence with instant per-region seek.

**Files here (7):**

```text
README.md                                                         1.3 KB
foo.2bit                                                          0.2 KB
foo.2bit.fa                                                       0.2 KB
sacCer3.2bit                                                     2.90 MB
sequence.bigendian.2bit                                           0.8 KB
sequence.fa                                                       1.8 KB
sequence.littleendian.2bit                                        0.8 KB
```

**Where they come from:** Whole-genome `sacCer3.2bit` (S. cerevisiae) from [UCSC hgdownload](https://hgdownload.soe.ucsc.edu/goldenPath/sacCer3/bigZips/); toy big- and little-endian files + `sequence.fa` source from [Biopython Tests/TwoBit](https://github.com/biopython/biopython/tree/master/Tests); `foo.2bit`+`.fa` pair from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** `sequence.fa`/`foo.2bit.fa` are the FASTA twins of the 2bit files; format described in UCSC's `twobit.c` (kent source) docs.
