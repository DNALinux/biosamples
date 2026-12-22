# BED

BED (Browser Extensible Data) is the UCSC Genome Browser's tab-delimited interval
format (chrom, start, end are the first three mandatory columns; bedN adds name/score,
thick blocks and RGB colour, with bed12 supporting the 12-field form from the 2002-era
browser). Adopted wholesale by the ENCODE project and by bedtools/aquarius-style
toolkits; used for intersect/merge/slop operations everywhere.

**Files here (4):**

```text
README.md                                                         1.1 KB
bed12.bed                                                         0.1 KB
bigbedtest.bed                                                    0.2 KB
dna_rna.bed                                                       0.4 KB
```

**Where they come from:** `bed12.bed`, `bed3.bed`… variant examples from [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests); `bigbedtest.bed` and `dna_rna.bed` from the same set.

**Reference files:** The `as/` folder holds the bed12/bed3 BigBed schema declarations matching some of these files. Informal spec: [UCSC bedTrackMeets](https://genome.ucsc.edu/FAQ/FAQformat.html#format1).
