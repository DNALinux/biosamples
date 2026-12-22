# PHYLIP

PHYLIP (Felsenstein, 1989) alignment format stores, for each sequence, a name
(truncated to 10 characters in classic sequential style) then the characters; the
interleaved variant wraps sequences in blocks of 10 columns; `.phyx` is the 'extended
phylip' from BioPerl that retains longer names. Nearly every phylogenetics package
(IQ-TREE, RAxML, MrBayes, PAML) reads it.

**Files here (7):**

```text
README.md                                                         1.4 KB
conglycinin.multiple.phy                                        402.6 KB
conglycinin.phy                                                   3.2 KB
horses.phy                                                        0.5 KB
interlaced.phy                                                    1.5 KB
primates.phyx                                                    16.0 KB
sequential.phy                                                    1.5 KB
```

**Where they come from:** `conglycinin.phy`, `conglycinin.multiple.phy` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); `horses.phy`, `interlaced.phy`, `sequential.phy`, `primates.phyx` from [Biopython Tests/Phylip](https://github.com/biopython/biopython/tree/master/Tests) and [Tests/ExtendedPhylip](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file. Format reference: the [PHYLIP documentation](http://evolution.genetics.washington.edu/phylip/doc/).
