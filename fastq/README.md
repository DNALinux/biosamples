# FASTQ

FASTQ stores a nucleotide sequence together with per-base Phred quality scores in a
four-line record (`@` header, sequence, `+` header repeat, qualities). It grew out of
Sanger-institute assembly pipelines in the late 1990s and became the universal output
format of high-throughput sequencing instruments (Illumina, SOLiD…). The variants matter:
Sanger encoding (Phred+33, ASCII offset 33) is the modern standard, while early Illumina
pipelines shipped Phred+64 and older Solexa data used Solexa+64. Almost every sequencing
tool reads it: cutadapt, fastp, BWA, bowtie2, STAR, FastQC, MultiQC, the Bio* libraries.
This folder contains examples in several encodings and styles — Sanger, Solexa, faked
Illumina, wrapped multi-line qualities, and gzip/bgzip-compressed files.

**Files here (12):**

```text
1_control_18S_2019_minq7.fastq.gz                                4.31 MB
1_control_trnL_2019_minq7.fastq                                  2.55 MB
README.md                                                         2.1 KB
example.fastq                                                     0.2 KB
example.fastq.bgz                                                 0.2 KB
example.fastq.gz                                                  0.1 KB
illumina_faked.fastq                                              0.1 KB
misc_dna_original_sanger.fastq                                    0.7 KB
sanger_93.fastq                                                   0.2 KB
solexa_example.fastq                                              0.6 KB
tricky.fastq                                                      0.4 KB
wrapping_as_illumina.fastq                                        0.9 KB
```

**Where they come from:** From [Biopython Tests/Quality](https://github.com/biopython/biopython/tree/master/Tests/Quality) plus the two FASTQ files seeded from [ToyokoLabs/Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** No formal standard exists; the Sanger/Illumina/NCBI encodings are documented in the [SAMtools FASTQ help](https://samtools.github.io/hts-specs/CRAMv3.pdf#CRAM.1.5) and MAQ docs. `example.fastq.gz`/`.bgz` are the compressed variants.
