# NBRF/PIR

PIR (Protein Information Resource / NBRF) is an early sequence database format
(1980s, Atlas of Protein Sequence and Structure): `>` (or `>P1;` for aligned) headers
with two description lines then the sequence. Used by Bio.SeqIO, old alignment pipelines,
MUSCLE's `-in msf/pir` readers.

**Files here (4):**

```text
DMA_nuc.pir                                                       2.4 KB
DMB_prot.pir                                                      1.4 KB
README.md                                                         0.9 KB
clustalw.pir                                                      5.1 KB
```

**Where they come from:** `DMA_nuc.pir`, `DMB_prot.pir`, `clustalw.pir` from [Biopython Tests/NBRF](https://github.com/biopython/biopython/tree/master/Tests/NBRF).

**Reference files:** Format reference: PIR documentation (Atlas appendix) and BioPython's NBRF chapter.
