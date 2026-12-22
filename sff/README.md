# SFF

SFF (Standard Flowgram Format) is the Roche/454 sequencer container: per-read
flow-order intensities converted on the fly to nucleotide flowgrams with quality and
trimming metadata. Used from 2005 to ~2016; `sfffile`, `sffinfo`, pyrosequencing
pipelines and Biopython's SFF reader handle it. It also includes the exported FASTA +
QUAL pair for the same reads — demonstrating the classic 'sff vs fa/qual' pair.

**Files here (6):**

```text
E3MFGYR02_random_10_reads.fasta                                   3.1 KB
E3MFGYR02_random_10_reads.qual                                    7.7 KB
E3MFGYR02_random_10_reads.sff                                    17.2 KB
E3MFGYR02_random_10_reads.sff.gz                                  9.1 KB
README.md                                                         1.2 KB
greek.sff                                                        63.8 KB
```

**Where they come from:** From [Biopython Tests/Roche](https://github.com/biopython/biopython/tree/master/Tests): `E3MFGYR02_random_10_reads.sff` variants (with/without index, gzipped), `greek.sff` and the exported `fasta`/`qual` pair.

**Reference files:** `E3MFGYR02_random_10_reads.fasta` + `.qual` are the companion exports of the sff. Format documented by Roche/454 (`SFF.spec`).
