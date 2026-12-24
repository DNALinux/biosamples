# A2M

A2M ('alignment to model' — a HMM-flavoured alignment format) uses lowercase for
insert columns and uppercase/gap for match columns, so a master HMM's consensus can be
read straight off the column structure. Consumed by HMMER3 tools and by HH-suite
consensus builders; emitted by kalign and msaprobs too.

**Files here (3):**

```text
README.md                                                         0.8 KB
clustalw.a2m                                                      1.2 KB
kalign.a2m                                                        0.1 KB
```

**Where they come from:** `clustalw.a2m` and `kalign.a2m` from [Biopython Tests/Clustalw](https://github.com/biopython/biopython/tree/master/Tests/Clustalw).

**Reference files:** Format reference: HH-suite/HMMER a2m documentation (see the HHblits manual).
