# BAM

BAM is the BGZF (blocked gzip) compressed binary form of SAM: it keeps every
alignment field of SAM but shrinks the file ~5× and allows fast random access through a
companion index. Introduced together with samtools in 2009, it is the working format for
variant calling, coverage analysis, pile-ups and browsers. The `.bai` (and the newer
`.csi`) index files in this folder are what `samtools view region:1-1000` uses to seek
into the file. Consumers: samtools, sambamba, Picard, GATK, deepTools, IGV, JBrowse.

**Files here (15):**

```text
README.md                                                         2.2 KB
bam1.bam                                                         17.3 KB
bam1_sorted.bam                                                  17.3 KB
bamExample.bam                                                   64.0 KB
colons.bam                                                        0.3 KB
colons.bam.bai                                                    0.4 KB
ex1.bam                                                         121.7 KB
ex1_header.bam                                                  121.8 KB
index.bam.csi                                                     0.1 KB
range.bam                                                        13.0 KB
range.bam.bai                                                     0.4 KB
test_input_1_a.bam                                                0.7 KB
test_input_1_b.bam                                                0.7 KB
test_input_1_c.bam                                                0.7 KB
view.fetch-pairs.bam                                              7.1 KB
```

**Where they come from:** Test alignments from [htslib](https://github.com/samtools/htslib/tree/develop/test) (`colons`, `range`, header-only variant), [samtools](https://github.com/samtools/samtools/tree/develop/test/dat) (`test_input_1_a`…) and [Biopython Tests](https://github.com/biopython/biopython/tree/master/Tests); `bamExample.bam` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** `colons.bam.bai`, `range.bam.bai` are the position index files for their BAM; `index.bam.csi` exemplifies the coordinate-sorted CSI index. Spec: [SAM v1](https://samtools.github.io/hts-specs/SAMv1.pdf), section 4 (The BAM format).
