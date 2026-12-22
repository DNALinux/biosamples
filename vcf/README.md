# VCF

The Variant Call Format (VCF) tab-delimitedly describes sequence variants with a
header of meta-information, one line per variant (CHROM, POS, ID, REF, ALT, QUAL, FILTER,
INFO, FORMAT, samples). Created by the 1000 Genomes project around 2010, it is the standard
output of variant callers: GATK, bcftools/mpileup, DeepVariant, FreeBayes. Bgzip-compressed
VCFs are indexed with Tabix (`.tbi`) or CSI (`.csi`) — some of those indexes sit in this
folder next to their files. gVCF (`.g.vcf`) extends VCF to also represent non-reference
blocks, which is what joint genotyping pipelines (GATK HaplotypeCaller) emit.

**Files here (17):**

```text
HiSeq.10000.vcf.bgz                                             497.3 KB
HiSeq.10000.vcf.bgz.tbi                                           2.5 KB
NA12891.vcf                                                       7.0 KB
README.md                                                         2.5 KB
breakpoint.vcf                                                    0.3 KB
ex2.vcf                                                           1.6 KB
example.g.vcf                                                     9.1 KB
gtcheck.g.vcf                                                     0.4 KB
index.vcf                                                        67.3 KB
modhdr.vcf.gz                                                     0.2 KB
modhdr.vcf.gz.csi                                                 0.1 KB
phased.vcf                                                        1.3 KB
phased.vcf.idx                                                    0.3 KB
structuralvariants.vcf                                            1.7 KB
test.vcf.bgz                                                      0.8 KB
test.vcf.bgz.tbi                                                  0.1 KB
vcfexampleV3.2.vcf                                                0.6 KB
```

**Where they come from:** Spec examples and real data: `ex2.vcf` (classic spec example), `phased.vcf`, `structuralvariants.vcf`, `NA12891.vcf` (a real 1000 Genomes sample) from [htsjdk variant tests](https://github.com/samtools/htsjdk/tree/master/src/test/resources/htsjdk/variant); bgzip+index examples from the same set; `index.vcf`/`modhdr.vcf.gz` from [htslib](https://github.com/samtools/htslib/tree/develop/test); `example.g.vcf` and `gtcheck.g.vcf` (gVCF records) derived from [bcftools test data](https://github.com/samtools/bcftools/tree/master/test).

**Reference files:** `modhdr.vcf.gz.csi`, `HiSeq.10000.vcf.bgz.tbi`, `test.vcf.bgz.tbi`, `phased.vcf.idx` are index companions. Spec: [VCF v4.4](https://samtools.github.io/hts-specs/VCFv4.4.pdf).
