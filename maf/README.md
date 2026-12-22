# MAF

MAF (Multiple Alignment Format) is the UCSC format for multiple alignments —
scored blocks of aligned species rows with coordinates per genome, emitted by the multiz/
chain-net comparative pipeline (2003) and by LASTZ/LAST alignments. Served as `.maf.gz`
on the genome browser and read by Bio.AlignIO.

**Files here (7):**

```text
README.md                                                         1.2 KB
bigMaf.as                                                         0.3 KB
bug2453.maf                                                       1.1 KB
humor.maf                                                        33.1 KB
ucscSample.maf                                                    6.6 KB
ucscSimpleExample.maf                                             0.6 KB
ucsc_test.maf                                                     1.3 KB
```

**Where they come from:** `bug2453.maf`, `humor.maf`, `ucsc_test.maf` from [Biopython Tests/MAF](https://github.com/biopython/biopython/tree/master/Tests); `ucscSample.maf`, `ucscSimpleExample.maf`, LAST/LASTZ outputs from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** `bigMaf.as` declares the BigBed schema used to index MAFs (see `bigbed/`). Spec: [MAF format](https://genome.ucsc.edu/FAQ/FAQformat.html#format5).
