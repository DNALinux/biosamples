# GFA

GFA (Graphical Fragment Assembly, v1.0 in 2016 by Heng Li et al., v2.0
in 2020) encodes assembly and variation graphs — segments (S), links (L), paths (P/W)
and their overlaps — as a plain text graph. Native format of miniasm, hifiasm, gfatools,
vg and GBZ tools; parsed by Biopython's experimental GFA reader.

**Files here (4):**

```text
README.md                                                         0.9 KB
fake_gfa2.gfa                                                     0.0 KB
seq.gfa                                                          17.8 KB
seq_with_len.gfa                                                 14.9 KB
```

**Where they come from:** `seq.gfa`, `seq_with_len.gfa` (GFA1 variants) and `fake_gfa2.gfa` (GFA2 style) from [Biopython Tests/GFA](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** Spec: the [GFA1/GFA2 specifications](https://github.com/GFA-spec/GFA-spec) maintained by the authors of the format.
