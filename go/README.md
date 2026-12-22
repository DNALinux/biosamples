# Gene Ontology associations

GAF is the Gene Ontology consortium's Gene Association Format (2001): two header
lines and 17 tab-separated fields per assertion (DB, gene, GO ID, evidence code…). GPI
stores protein complex/collection metadata. These files map yeast/human gene products to
GO terms and are consumed by AmiGO, owltools, goatools, GOStats and virtually all GO-based
enrichment tools.

**Files here (4):**

```text
README.md                                                         1.0 KB
gene_association.goa_yeast.1.gaf                                 49.9 KB
goa_human_sample.gpi                                              2.6 KB
goa_yeast.gaf                                                    99.2 KB
```

**Where they come from:** `goa_yeast.gaf`, `gene_association…gaf`, `goa_human_sample.gpi` from [Biopython Tests/UniProt](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file. Format: the [GO annotation file guide](https://geneontology.org/docs/go-annotation-file-gaf-syntax/).
