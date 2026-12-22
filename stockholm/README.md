# Stockholm

Stockholm is the alignment format of the Pfam and Rfam databases and the HMMER3
'--cpu' text MSA: `#=GF`/`#=GC`/`#=GS` annotation lines (Pfam families, reference
annotations, per-sequence metadata) plus aligned blocks in blocks-of-5 style. Also the
native input of hmmbuild's MSA consumption.

**Files here (5):**

```text
README.md                                                         1.0 KB
cath1.sth                                                         0.7 KB
example.sth                                                       1.3 KB
globins45.ali                                                    15.8 KB
pfam1.seed.txt                                                    1.8 KB
```

**Where they come from:** Files from [Biopython Tests/Stockholm](https://github.com/biopython/biopython/tree/master/Tests) (`example.sth`, `cath1.sth`…, and Pfam seed alignments as `pfam*seed.txt`), plus `globins45.ali` (an HMMER MSA) now placed in `hmmer/`.

**Reference files:** Spec: the HMMER manual's [Stockholm](http://eddylab.org/software/hmmer/) section and the Pfam/Rfam alignment page.
