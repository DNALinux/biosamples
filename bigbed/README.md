# BigBed

BigBed indexes BED-style annotations in an on-disk B-tree, created with
`bedToBigBed` (Kent et al. 2010). The schema of the extra columns is declared in an
autoSQL (`.as`) file — several such schemas (`chromAlias`, genePred, chain, narrowPeak,
psl) are found in `as/`. Consumed directly by UCSC, IGV, and the bigBedToBed tool family.

**Files here (7):**

```text
README.md                                                         1.3 KB
bed12.bb                                                         19.5 KB
bigChain.bb                                                      19.6 KB
bigGenePred.bb                                                  134.1 KB
bigNarrowPeak.bb                                                 18.9 KB
bigbedtest.bb                                                    13.1 KB
chromAlias.bb                                                    42.8 KB
```

**Where they come from:** `bed12.bb`, `bigbedtest.bb` from [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests); `bigGenePred.bb`, `bigNarrowPeak.bb`, `bigChain.bb`, `chromAlias.bb` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** `as/` holds the autoSQL schema declarations these files rely on. Spec: [BigBed description](https://genome.ucsc.edu/goldenPath/help/bigBed.html); Kent 2010 paper.
