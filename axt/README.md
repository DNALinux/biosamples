# AXT

AXT (alignment eXTenTion?) stores pairwise, gap-containing alignments — one record
per alignment block with its quality score ('match/mismatch summary', from the 2002-2003
BLASTZ/chimp pipeline of Webb Miller's group). Consumed by `axtChain`/`axtToMaf` and the
browser's comparative tracks.

**Files here (2):**

```text
README.md                                                         0.8 KB
chr1_GL456213_random.mm10.rn5.net.axt.gz                         20.2 KB
```

**Where they come from:** `chr1_GL456213_random.mm10.rn5.net.axt.gz` from [UCSC hgdownload](https://hgdownload.soe.ucsc.edu/goldenPath/mm10/vsRn5/axtNet/) — one of the small per-scaffold AXTs of the mouse-rat alignment.

**Reference files:** Chain/net equivalents are in `chain/` and `net/`. Spec: [AXT format](https://genome.ucsc.edu/goldenPath/help/axt.html).
