# Clustal alignment

The Clustal format — consensus/identity line below each block of each alignment
('CLUSTAL W' header, ':'/'.'/' ' identity marks) — was born with the original Clustal
(Higgins & Sharp 1988) and has been the human-readable MSA output of ClustalW/Omega,
MUSCLE, MAFFT, ProbCons and kalign ever since. Parsed by Bio.AlignIO, bioperl, and
virtually every MSA tool.

**Files here (8):**

```text
README.md                                                         1.3 KB
clustalw.aln                                                      3.3 KB
example.aln                                                      19.8 KB
muscle.aln                                                        3.8 KB
opuntia.aln                                                       2.4 KB
probcons.aln                                                      0.8 KB
promals3d.aln                                                    11.6 KB
protein.aln                                                      15.3 KB
```

**Where they come from:** `example.aln`, `conglycinin…fasta`-derived seeds from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); numerous aligner outputs (`clustalw`, `muscle`, `probcons`, `protein`, `promals3d` files) from [Biopython Tests/Clustalw](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file; format documented in the Clustal/Omega manual.
