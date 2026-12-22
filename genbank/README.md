# GenBank / GenPept

The GenBank flat file format is NCBI's classic record format: a LOCUS header block,
a feature table (source, CDS, gene…), then BASE COUNT and the ORIGIN sequence.
Created with the GenBank database in 1982 and shared (with ENA/EMBL and DDBJ) in the
INSDC consortium. GenPept (`.gp`) applies the same layout to protein records. Parsed by
every Bio* toolkit, Clustal Omega's input prep, SnapGene, Benchling, ApE…

**Files here (19):**

```text
BcrA.gp                                                           2.3 KB
EU851978.gbk                                                      5.0 KB
HM138502.gbk                                                      4.3 KB
KF527485.gbk                                                      4.6 KB
NC_000932.gb                                                    298.5 KB
NC_000932.gb.bgz                                                 90.1 KB
NC_005816.gb                                                     31.1 KB
NC_006581.gb                                                    674.1 KB
NC_012920.1.gbk                                                  68.9 KB
README.md                                                         2.4 KB
a19.gp                                                            2.2 KB
addgene-plasmid-11664-sequence-180430.gbk                        19.1 KB
casein.gb                                                        30.8 KB
cor6_6.gb                                                        14.6 KB
cor6_6.gb.bgz                                                     4.3 KB
pBAD30.gb                                                         8.6 KB
protein_refseq.gb                                                 2.1 KB
tls_KDHP01000000.gb                                               1.8 KB
tsa_acropora.gb                                                   2.2 KB
```

**Where they come from:** `NC_006581.gb`, `casein.gb`, `BcrA.gp`, `a19.gp` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); `NC_000932.gb` (chloroplast), `cor6_6.gb` (multiple records), `protein_refseq.gb`, `tsa_acropora.gb`, `tls…gb`, addgene plasmid files, `pBAD30.gb` (BioBrick plasmid) from [Biopython Tests/GenBank](https://github.com/biopython/biopython/tree/master/Tests); mt-genome `NC_012920.1.gbk` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** `NC_000932.gb.bgz` and `cor6_6.gb.bgz` are the bgzip-compressed variants. Format: [GenBank format spec](https://www.ncbi.nlm.nih.gov/Sitemap/samplerecord.html) in the NCBI handbook.
