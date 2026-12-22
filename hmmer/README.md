# HMMER outputs

HMMER3 (Eddy lab) emits three textual result styles: the long-form text report,
the `--tblout` tabular summary, and the `--domtblout` domain table (used downstream by
hmmscan-style annotation pipelines, e.g. to build eggNOG/Pfam summaries). This folder
also holds a `.ali` stockholm-style profile alignment used for hmmbuild.

**Files here (6):**

```text
README.md                                                         1.1 KB
domtab_30_hmmscan_001.out                                         3.3 KB
domtab_30_hmmsearch_001.out                                       4.1 KB
tab_30_hmmscan_001.out                                            2.2 KB
text_20_hmmsearch_001.out                                       148.8 KB
text_21_hmmpfam_001.out                                           1.9 KB
```

**Where they come from:** `tab_30_hmmscan…`, `domtab_30…`, `text_20…`, `text_21…` from [Biopython Tests/Hmmer](https://github.com/biopython/biopython/tree/master/Tests); `globins45.ali` from [Biopython Tests/Stockholm](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** Format reference: the [HMMER User Guide](http://eddylab.org/software/hmmer/Userguide.pdf).
