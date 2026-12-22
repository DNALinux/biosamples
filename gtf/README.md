# GTF

GTF (Gene Transfer Format) is GFF2 with an Ensembl-defined gene/transcript id
convention (`gene_id`, `transcript_id` attributes). Made standard by Ensembl and GENCODE
releases around 2002, it remains the annotation input of splice-aware aligners and
transcript assemblers: STAR, HISAT2, StringTie, Cufflinks, featureCounts.

**Files here (4):**

```text
README.md                                                         0.9 KB
refGene.gtf                                                       0.7 KB
single_cds.gtf                                                    0.2 KB
transcript_id.gtf                                                 0.7 KB
```

**Where they come from:** Three small files (`refGene.gtf`, `single_cds.gtf`, `transcript_id.gtf`) from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** No index files included. Format description: [GENCODE GTF page](https://www.gencodegenes.org/pages/format.html) (based on Ensembl's 2010 GTF document).
