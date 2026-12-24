# BGZF

BGZF (Blocked GNU Zip Format, part of the 2009 hts-specs) is gzip composed of 64 KB
blocks carrying extra `BC` fields, enabling indexed random access for BAM/BCF/tabix files.
`.gzi` files sit next to the compressed data and index the block offsets.

**Files here (3):**

```text
README.md                                                         0.8 KB
bgziptest.txt.gz                                                  0.2 KB
bgziptest.txt.gz.gzi                                              0.1 KB
```

**Where they come from:** `bgziptest.txt.gz` + `bgziptest.txt.gz.gzi` from [htslib](https://github.com/samtools/htslib/tree/develop/test).

**Reference files:** `bgziptest.txt.gz.gzi` is the companion index for `bgziptest.txt.gz`. Spec: [hts-specs BGZF section](https://samtools.github.io/hts-specs/SAMv1.pdf) appendix.
