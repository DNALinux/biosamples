# Primer3

Primer3 (Rozen & Skaletsky, Whitehead, 1996) designs PCR/multiplex/sequencing
primers. Its input format is a record of PRIMER_* key-value lines (as in the `template`
here, the classic `Boulder IO` style) and its outputs are similar records (the
`.primer3` files). Consumed by Primer3Plus, primer3-py, EMBOSS's eprimer3 wrappers.

**Files here (5):**

```text
NirK.primer3                                                      7.0 KB
README.md                                                         1.0 KB
bac_find.primer3                                                  0.9 KB
cds_forward.primer3                                               0.4 KB
template                                                          0.2 KB
```

**Where they come from:** `NirK.primer3`, `bac_find.primer3`, `cds_forward.primer3` from [Biopython Tests/Emboss](https://github.com/biopython/biopython/tree/master/Tests); `template` moved from the Py4Bio seed (Py4Bio).

**Reference files:** Format reference: the [Primer3 manual](https://primer3.org/manual.html).
