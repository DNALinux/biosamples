# Mauve XMFA

Extensible Multi-FASTA (XMFA) is the output of progressiveMauve (Darling et al.,
2004): locally-collinear blocks (LCBs) of one or more genomes, each with coordinates and
gap-filled sequence — the standard whole-genome rearrangement alignment format. Consumed
by Mauve's viewers, Mugsy and Biopython's experimental readers.

**Files here (4):**

```text
README.md                                                         1.0 KB
combined.xmfa                                                     0.6 KB
simple.xmfa                                                      28.2 KB
simple.xmfa.backbone                                              0.2 KB
```

**Where they come from:** `simple.xmfa`, `combined.xmfa`, `simple.xmfa.backbone` from [Biopython Tests/Mauve](https://github.com/biopython/biopython/tree/master/Tests/Mauve).

**Reference files:** `simple.xmfa.backbone` is the companion backbone (the LCB summary) of the same alignment. Format: Mauve manual.
