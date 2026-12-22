# BCF2

BCF (Variant Call Format's binary counterpart, version 2) stores the same
information as VCF but in a compact BGZF-based binary stream with dictionary-encoded
INFO/FORMAT keys. It is what `bcftools view -Ob` produces for large-scale variant work:
faster parsing, smaller files, indexable with `.csi`. Introduced with bcftools 1.x (2014)
after the failed BCF1 experiment; htsjdk also reads/writes it.

**Files here (7):**

```text
BCFVersion22Uncompressed.bcf                                      1.6 KB
README.md                                                         1.4 KB
VcfThatLacksAnIndex.bcf                                           7.3 KB
ex2.bgzf.bcf.csi                                                  0.1 KB
index.bcf.csi                                                     0.1 KB
serialization_test.bcf                                            7.3 KB
serialization_test.bcf.idx                                        1.1 KB
```

**Where they come from:** `BCFVersion22Uncompressed.bcf`, `VcfThatLacksAnIndex.bcf`, `serialization_test.bcf` and its `.idx` from [htsjdk variant tests](https://github.com/samtools/htsjdk/tree/master/src/test/resources/htsjdk/variant); `ex2.bgzf.bcf.csi` (spec-example index) same repo; `index.bcf.csi` from [htslib](https://github.com/samtools/htslib/tree/develop/test).

**Reference files:** `index.bcf.csi` and `ex2.bgzf.bcf.csi` are the BCF coordinate indexes. Spec: [BCF v2](https://samtools.github.io/hts-specs/VCFv4.4.pdf#bcf).
