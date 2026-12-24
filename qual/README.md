# PHRED quality

.qual (Ewing & Green 1998) is one Phred quality value in ASCII decimal per line,
matched line-for-line to a FASTA counterpart — the pre-FASTQ way to carry base-calling
quality. Used by phred/phrap/consed and Bio.SeqIO.

**Files here (2):**

```text
README.md                                                         0.7 KB
example.qual                                                      0.3 KB
```

**Where they come from:** `example.qual` from [Biopython Tests/Quality](https://github.com/biopython/biopython/tree/master/Tests/Quality) (its FASTA companion lives in `fasta/`).

**Reference files:** `fasta/example.fasta` is the sequence half of this record pair; format described in the Phred/Phrap documentation.
