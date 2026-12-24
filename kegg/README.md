# KEGG records & KGML

KEGG flat-file entries (compound, enzyme, gene, reaction) mirror the KEGG REST
records of the Kyoto Encyclopedia of Genes and Genomes (Kanehisa & Goto, 2000); KGML is
KEGG's XML markup of metabolic pathway graphs. Consumed by BioPython (Bio.KEGG), pathview,
iPath and Reactome-style renderers.

**Files here (4):**

```text
README.md                                                         0.9 KB
compound.sample                                                  16.0 KB
enzyme.new                                                        3.8 KB
ko00010.xml                                                      66.3 KB
```

**Where they come from:** `compound.sample`, `enzyme.new`, `ko00010.xml` (a KGML) from [Biopython Tests/KEGG](https://github.com/biopython/biopython/tree/master/Tests/KEGG).

**Reference files:** `ko00010.xml` is a KGML: [KGML description](https://www.genome.jp/kegg/xml/docs/).
