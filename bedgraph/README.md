# BedGraph

BedGraph is BED with a fourth data-value column plus an optional
`track type=bedGraph` header — the modern replacement of the older Wiggle format for
dense per-coordinate numeric tracks (coverage, conservation, methylation). Rendered by
UCSC, IGV and deepTools; convertable into BigWig with `bedGraphToBigWig`.

**Files here (3):**

```text
README.md                                                         0.9 KB
test_stats.bedgraph                                              22.1 KB
track.bedgraph                                                    0.5 KB
```

**Where they come from:** `track.bedgraph` and `test_stats.bedgraph` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data) (`test/data/wig`).

**Reference files:** A BigWig made from a similar bedGraph exists in `bigwig/`. Informal spec: [UCSC format pages](https://genome.ucsc.edu/FAQ/FAQformat.html#format8).
