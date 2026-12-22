# ENCODE peak formats

narrowPeak, broadPeak and gappedPeak are the ENCODE project's summit-file formats
(from the 2010s TF/dnase pipeline, MACS2/SICER outputs): chrom/start/end, score,
statistic and (in narrowPeak) fold-enrichment and q-value; gappedPeak adds block columns
for gapped peaks. Consumed by MACS2, bedtools intersect, IGV bigBed tracks (see
`bigbed/bigNarrowPeak.bb`) and pybedtools.

**Files here (4):**

```text
README.md                                                         1.0 KB
broadPeak.bed                                                     0.3 KB
gappedPeak.bed                                                    0.1 KB
narrowPeak.bed                                                    0.3 KB
```

**Where they come from:** `narrowPeak.bed`, `broadPeak.bed`, `gappedPeak.bed` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** A bigBed of the narrowPeak schema is in `bigbed/`; the autoSQL definitions ship with UCSC's kent tools. Format: [ENCODE broadPeak/narrowPeak pages](https://genome.ucsc.edu/FAQ/FAQformat.html#format13).
