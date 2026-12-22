# GFF / GFF3

The General Feature Format (GFF) is a 9-column, tab-delimited text format for
annotations on a reference sequence: genes, mRNAs, exons, repeats, variants. Originated at
the Sanger Centre in 1997; version 2 was adopted by Ensembl, while GFF3 (2009 specification
at sequenceontology.org) is the current standard, with directives (`##gff-version 3`),
FASTA-embedded sections and phase semantics. Used by Ensembl/NCBI (RefSeq) for release
annotation, Apollo, JBrowse, gffread/gffcompare, GenomeTools and the Bio* libraries.

**Files here (8):**

```text
GCF_040556925.1_ASM4055692v1_genomic.gff                        364.4 KB
NC_009084.gff                                                     1.9 KB
README.md                                                         1.6 KB
TAIR10_GFF3_genes.gff.bz2                                        4.31 MB
canonical.eden.sorted.gff3                                        1.8 KB
gene.sorted.gff3                                                  4.8 KB
multi_line_feature.gff3                                           1.2 KB
utr.gff                                                           2.0 KB
```

**Where they come from:** `GCF_040556925.1_ASM4055692v1_genomic.gff` (RefSeq bacterial release) and bgzipped TAIR GFF3 seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); several GFF3 variants (`canonical.eden.sorted.gff3`, `multi_line_feature.gff3`…) from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** `TAIR10_GFF3_genes.gff.bz2` is the compressed whole-genome variant. Spec: [GFF3](https://github.com/The-Sequence-Ontology/Specifications/blob/master/gff3.md).
