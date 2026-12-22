# Chain

A UCSC chain file stores a series of colinear alignment blocks with gaps allowed,
linking two assemblies — the format created by `axtChain` and consumed by `liftOver`,
`CrossMap`, `pyliftover` and the browser's 'convert' machinery. Here you find short
human/platypus/rhesus lift chains.

**Files here (4):**

```text
README.md                                                         0.8 KB
calJac3ToCalJac4.chain                                            0.1 KB
dna_rna.chain                                                     0.4 KB
hg19ToHg38.chain                                                  0.1 KB
```

**Where they come from:** `calJac3ToCalJac4.chain`, `hg19ToHg38.chain` etc. from [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** Spec: [chain format](https://genome.ucsc.edu/goldenPath/help/chain.html) on the UCSC genome site; companion NET files in `net/`.
