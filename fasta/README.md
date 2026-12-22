# FASTA

FASTA is the most widely used sequence exchange format in biology: one or more
records, each starting with a `>` header line (identifier plus free description) followed
by the sequence. It appeared with the 1985 FASTA search program of Bill Pearson and David
Lipman, which in turn borrowed the record style from William Fitch's earlier
"Pearson-WRF" files. Almost every tool touches it: BLAST, EMBOSS, samtools (as reference
genome), HMMER, Clustal, MUSCLE, PyMOL (sequences extracted from structures), the Bio*
toolkits and countless others. Inside this folder you find nucleotide, protein, CDS and
feature-flavoured variants: wrapped and unwrapped protein alignments, single- vs
multi-record files, lowercase-masked genomic regions, whole-genome and whole-transcriptome
dumps (TAIR10), a PDB-derived protein database (`pdbaa`), and the UniVec vector-sequence
library used for contamination screening.

**Files here (39):**

```text
3seqs.fas                                                         0.2 KB
NC_005816.faa                                                     2.9 KB
NC_005816.ffn                                                     6.7 KB
NC_005816.fna                                                     9.6 KB
Q5R5X8.fas                                                        0.5 KB
README.md                                                         4.2 KB
TAIR10_cds_20101214_updated                                     47.16 MB
TAIR10_seq_20101214_updated                                       0.1 KB
bioinfo/seqs/15721870.fasta                                       8.0 KB
bioinfo/seqs/218744616.fasta                                      7.6 KB
bioinfo/seqs/2623545.fasta                                        4.1 KB
bioinfo/seqs/4586830.fasta                                        7.6 KB
bioinfo/seqs/513419.fasta                                         0.2 KB
bioinfo/seqs/513710.fasta                                         0.1 KB
bioinfo/seqs/513717.fasta                                         0.1 KB
bioinfo/seqs/513718.fasta                                         0.1 KB
bioinfo/seqs/513719.fasta                                         0.1 KB
bioinfo/seqs/63108399.fasta                                       3.4 KB
bioinfo/seqs/6598312.fasta                                        4.1 KB
bioinfo/seqs/7415878.fasta                                        3.3 KB
bioinfo/seqs/7638455.fasta                                        3.4 KB
c1.fa                                                             0.0 KB
c1.fa.fai                                                         0.0 KB
cas9align.fasta                                                  11.3 KB
conglycinin.fasta                                                 3.0 KB
ex1.fa                                                            3.1 KB
example.fasta                                                     0.1 KB
fasta22.fas                                                       0.4 KB
hsc1.fasta                                                       57.1 KB
input4align.fasta                                                 1.1 KB
pdbaa.fasta                                                      10.6 KB
prot.fas                                                          0.7 KB
sampleX.fas                                                       0.3 KB
seqA.fas                                                          0.1 KB
t3.fasta                                                          0.4 KB
t3beta.fasta                                                      1.1 KB
vectorssmall.fasta                                               42.0 KB
xx.fa                                                             0.1 KB
xx.fa.fai                                                         0.0 KB
```

**Where they come from:** Seeded from [ToyokoLabs/Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples) (`samples/`); the NCBI accession files under `bioinfo/seqs/` come from the same repository. `ex1.fa`, `xx.fa`, `c1.fa`, `NC_005816.*` and `example.fasta` were added from [Biopython Tests](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No index or companion files included; UniVec_Core (in `blastdb/`) is the companion vector-sequence reference for screening. Formal description: the NCBI BLAST manual's FASTA section.
