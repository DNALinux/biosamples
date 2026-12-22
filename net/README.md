# Net

The UCSC net format describes a chain alignment at the whole-chromosome/genome level:
it nests chains inside 'nets' with coverage statistics, produced by `chainNet` from
`.chain` inputs. It is the backbone over which AXT pairwise alignments are emitted
(`netToAxt`). This file is the entire hg38→panTro6 alignment.

**Files here (2):**

```text
README.md                                                         0.7 KB
hg38.panTro6.net.gz                                             26.03 MB
```

**Where they come from:** `hg38.panTro6.net.gz` from [UCSC hgdownload](https://hgdownload.soe.ucsc.edu/goldenPath/hg38/vsPanTro6/).

**Reference files:** The matching AXT file is in `axt/`; chain counterparts from Biopython tests are in `chain/`. Spec: [net format](https://genome.ucsc.edu/goldenPath/help/net.html).
