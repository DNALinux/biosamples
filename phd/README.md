# PHRED PHD

PHD ('phd' format) stores per-base nucleotide calls with their Phred quality, peak
index and trace information — output of the Phred base caller (Ewing & Green, 1998) and
input for phrap/consed assemblies. The variants here include 454- and Solexa-derived
calls.

**Files here (5):**

```text
README.md                                                         0.9 KB
phd1.phd                                                         28.7 KB
phd2                                                              1.9 KB
phd_454                                                           0.5 KB
phd_solexa                                                        0.7 KB
```

**Where they come from:** `phd1` (the sample seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples)), `phd2`, `phd_454`, `phd_solexa` from [Biopython Tests/Phd](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file; the format is described in the Phred documentation.
