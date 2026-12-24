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
README.md                                                        14.2 KB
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

## The format, header and columns

A VCF file has meta-information lines starting with `##`, one `#CHROM`
header line, and then one line per variant with tab-separated columns. Here
are selected header lines and the first record of `ex2.vcf`:

```text
##fileformat=VCFv4.1
##contig=<ID=20,length=62435964,assembly=B36,md5=f126cdf8a6e0c7f379d618ff66beb2da,species="Homo sapiens">
##INFO=<ID=NS,Number=1,Type=Integer,Description="Number of Samples With Data">
##INFO=<ID=AF,Number=A,Type=Float,Description="Allele Frequency">
##INFO=<ID=DB,Number=0,Type=Flag,Description="dbSNP membership, build 129">
##FILTER=<ID=q10,Description="Quality below 10">
##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">
##FORMAT=<ID=GQ,Number=1,Type=Integer,Description="Genotype Quality">
#CHROM	POS	ID	REF	ALT	QUAL	FILTER	INFO	FORMAT	NA00001	NA00002	NA00003
20	14370	rs6054257	G	A	29.1	.	NS=3;DP=14;AF=0.5;HOMSEQ;DB	GT:GQ:DP:HQ:CNL	0|0:48:1:25,30:10,20	1|0:48:8:49,51:.	./.:43:5:.,.:1
```

| Column | Value here | Meaning |
|---|---|---|
| CHROM | `20` | reference contig |
| POS | `14370` | 1-based position of REF |
| ID | `rs6054257` | variant identifier, or `.` |
| REF | `G` | reference allele |
| ALT | `A` | alternate allele(s), comma-separated |
| QUAL | `29.1` | quality, or `.` |
| FILTER | `.` | `PASS`, `.` or `;`-separated failed filters |
| INFO | `NS=3;DP=14;AF=0.5;HOMSEQ;DB` | `key=value` entries and bare flags |
| FORMAT | `GT:GQ:DP:HQ:CNL` | colon-separated genotype field names |
| sample | `0\|0:48:1:25,30:10,20` | one column per sample, values in FORMAT order |

The eight fixed columns are followed by one column per sample named on the
`#CHROM` line. Fields within INFO are separated by `;`; fields within a
sample are separated by `:`. `HOMSEQ` and `DB` are INFO flags without a
value; the last sample has missing genotype `./.` and missing HQ values
`.,.`. A genotype uses `|` for phased alleles (`0|0`, `1|0`) and `/` for
unphased ones (`0/0`, `1/2`). Allele index 0 is REF; in the third record of
`ex2.vcf`, ALT `G,T` has two alternates and the genotypes are `1|2`, `2|1`
and `2/2`. The fifth record is an indel: REF `GTC`, ALT `G,GTCT`.

The header lines declare the meaning and type of every INFO, FILTER, FORMAT
and ALT key, plus contig lengths. `##FILTER=<ID=q10,...>` and
`##FORMAT=<ID=GQ,...>` are what let a parser know that `GT` is a string and
`GQ` an integer. `##phasing=partial` appears in `test.vcf.bgz` and
`##phasing` metadata is common in phased files.

### Standard variants and special cases in this folder

- `ex2.vcf` (VCFv4.1, 17 meta lines, 5 records, 3 samples): the classic
  three-sample example. It shows a missing QUAL and FILTER (`q10;s50`),
  a multiallelic site, a missing ALT (`T	.` at 20:1230237 with genotype
  `./.`), a microsatellite indel, and a flag-only INFO entry (`HOMSEQ`).
- `vcfexampleV3.2.vcf` (5 meta lines, 4 records): an older example whose
  first line is `##format=VCRv3.2`, not `##fileformat=...`. Its FILTER
  column uses `0` for passing records instead of `PASS`, and it has no
  contig or INFO type definitions. The records are at different positions
  from `ex2.vcf` (for example 20:15330 and 20:120237).
- `phased.vcf` (VCFv4.1, 17 meta lines, 2 records): the two `ex2.vcf`
  records at 20:17330 and 20:1110696. Genotypes include `0|0`, `0|1`, `0/0`,
  `1|2`, `2|1` and `2/2`, so both phased and unphased separators appear in
  the same file.
- `NA12891.vcf` (VCFv4.1, 97 meta lines, 3 records, one sample `NA12891`):
  real 1000 Genomes-style data. Its header contains one very long
  `##GATKCommandLine.SelectVariants=...` line; records have INFO
  `AC=0;AF=0.00;AN=2`, FORMAT `GT:IGC`, and QUAL/FILTER `.`. The first
  record is `1	14804874	exm-rs7555566	A	G	.	.	AC=0;AF=0.00;AN=2	GT:IGC	0/0:0.8139954`.
- `index.vcf` (VCFv4.2, 106 meta lines, 621 records, sample `ERS220911`):
  htslib test data from `bcftools mpileup`. All records have FORMAT `PL`;
  619 have ALT `<*>` and two are multiallelic with a real ALT plus `<*>`:
  `2	4999999	.	T	C,<*>	0	.	...	PL	32,0,33,35,36,68` and
  `10	3000066	.	G	A,<*>	0	.	...	PL	91,0,56,97,65,152`. The header
  defines `##ALT=<ID=*,Description="Represents allele(s) other than observed.">`.
  Records cover contigs 1 (191), 2 (219) and 10 (211).
- `breakpoint.vcf` (VCFv4.1, 3 meta lines, 2 records, no sample columns):
  two breakend records at the same position with INFO `SVTYPE=BND` and ALT
  `t[chr12:203540[` and `T[chr12:203540[`. Both have REF `T`, QUAL `36`
  and FILTER `.`. Note the first ALT uses a lowercase `t`.
- `structuralvariants.vcf` (VCFv4.2, 17 meta lines, 4 records, sample
  `SAMPLE1`): symbolic alleles `<DUP>`, `<DEL>` and `<INV>`, declared with
  `##ALT=<ID=DUP,...>` etc. The first record is `1	20	.	N	<DUP>	1	.	IMPRECISE;SVTYPE=DUP;END=4641652;END_CHR=1;STRAND_1=-;STRAND_2=+;SVLEN=4641632;METHOD=LUMPY;DP=90	GT:AO	1/1:90`.
  REF is `N`, QUAL is always `1`, and SVLEN is signed for the deletion.
- `test.vcf.bgz` (BGZF-compressed VCFv4.1, 18 meta lines, 5 records, 3
  samples): the same five positions as `ex2.vcf`, at 20:14370, 17330,
  1110696, 1230237 and 1234567, with different QUAL, FILTER, INFO and sample
  values (for example the 20:17330 record has FILTER `q10` instead of
  `q10;s50`, and 20:1230237 has genotype `0/0` instead of `./.`).
  `test.vcf.bgz.tbi` is its index.
- `HiSeq.10000.vcf.bgz` (BGZF-compressed VCFv4.0, 36 meta lines, 9965
  records, all chr1): a real Illumina/GATK-style call set. The `#CHROM`
  line ends `...FORMAT	NA12878	` with a trailing tab, creating an empty
  second sample column; `bcftools view` rejects it with
  `Empty sample name: trailing spaces/tabs in the header line?`. Records
  carry FORMAT `GT:AD:DP:GL:GQ`, INFO fields such as `AC`, `AF`, `AN`, `DP`,
  `MQ`, `QD`, `SB`, and FILTER values such as `FDRtranche...`, `PASS` and
  `LowQual`.
- `modhdr.vcf.gz` (BGZF-compressed VCFv4.3, 2 meta lines, 0 records): a
  header-only file with `##contig=<ID=chr22,length=51304566,IDX=1>`.
  `modhdr.vcf.gz.csi` is its CSI index.

### gVCF files

`example.g.vcf` and `gtcheck.g.vcf` represent non-variant regions as well as
variants. In gVCF, a record with ALT `.` covers the reference interval from
POS to the inclusive INFO `END`, usually with a FORMAT field such as `GQX`
and a genotype of `0/0`. `example.g.vcf` (VCFv4.1, 74 meta lines, sample
`SAMPLE99`, contig `22` of length 450) has 31 records:

```text
22	1	.	N	.	0	LowGQX	END=9;BLOCKAVG_min30p3a	GT:GQX:DP:DPF	.:.:0:0
22	10	.	C	.	0	LowGQX	END=20;BLOCKAVG_min30p3a	GT:GQX:DP:DPF	0/0:5:2:0
22	86	.	G	C	23	PASS	SNVSB=0;SNVHPOL=2	GT:GQ:GQX:DP:DPF:AD	0/1:56:23:22:0:16,6
22	205	.	T	.	0	PASS	.	GT:GQX:DP:DPF	0/0:72:36:0
```

The first two are non-variant blocks: `END=9` covers positions 1 to 9, and
the next block starts at 10. `example.g.vcf` has 28 non-variant blocks with
`END` and `BLOCKAVG_min30p3a`, one variant (22:86 G>C), and two non-variant
single-site records at 22:205 and 22:391 with INFO `.` and no END. Its
header declares `BLOCKAVG_min30p3a` as a flag, plus filters such as `LowGQX`
and `HighDepth` and FORMAT `GQX`.

`gtcheck.g.vcf` (VCFv4.2, 4 meta lines, sample `b`) is a tiny gVCF example:

```text
chr1	1	.	A	C	.	.	.	GT	0/1
chr1	2	.	A	<*>	.	.	END=5	GT	0/0
chr1	6	.	A	.	.	.	.	GT	0/0
chr1	7	.	A	<*>	.	.	END=10	GT	0/0
```

Here `<*>` is the spanning-deletion/non-variant allele used with `END` and
`0/0`, while `.` is a plain non-variant reference record. Both forms can
appear in the same toolchain; `index.vcf` also uses `<*>` for non-variant
sites.

### BGZF files and index sidecars

`HiSeq.10000.vcf.bgz`, `modhdr.vcf.gz`, `test.vcf.bgz`, and the `.tbi`/`.csi`
index files are all BGZF-compressed: each starts `1f 8b 08 04 ... 42 43 02 00`
and ends with an empty BGZF EOF block. Plain gzip can decompress them, but
the `.tbi`/`.csi` indexes rely on BGZF block boundaries.

- `test.vcf.bgz.tbi` and `HiSeq.10000.vcf.bgz.tbi` decompress to a file
  starting `TBI\1`. For `test.vcf.bgz.tbi`, the header records `n_ref = 1`,
  format 2 (VCF), sequence column 1, begin column 2, end column 0, meta
  character `#`, skip 0, and one sequence name, `20`. The HiSeq index has
  the same tabix layout with sequence name `chr1`.
- `modhdr.vcf.gz.csi` decompresses to `CSI\1` with `min_shift = 14` and
  `depth = 6`; its auxiliary block holds the tabix column configuration.
  CSI is the newer index format used when coordinates exceed the tabix/BAI
  range, and also for BCF and BAM.
- `phased.vcf.idx` is not tabix or CSI. It starts with the ASCII magic
  `TIDX`, followed by version 1, and is an htsjdk Tribble index. It embeds
  an absolute path from the build machine
  (`file:///Users/emeryj/hellbender/htsjdk/src/test/resources/htsjdk/variant/phased.vcf`).
  `phased.vcf` is uncompressed, so this index is not usable by tabix.

### Things a reader must cope with

- **POS is 1-based; END is inclusive.** Blocks in `example.g.vcf` run
  `1..9`, `10..20`, `21..26`, so the next POS is END + 1. AXT uses 1-based
  inclusive coordinates too, but BAM, PSL, chain, net and MAF are 0-based.
- **Version and header quirks.** `vcfexampleV3.2.vcf` has
  `##format=VCRv3.2` and uses `0` in FILTER for PASS. `HiSeq.10000.vcf.bgz`
  has a trailing tab on `#CHROM`, giving an empty sample name that current
  bcftools refuses to parse. Always read the header before assuming VCF 4.x
  columns or `PASS`.
- **gVCF uses two different non-variant spellings.** ALT `.` with `END` and
  ALT `<*>` with `END` both occur (`example.g.vcf`, `gtcheck.g.vcf`,
  `index.vcf`), and a non-variant record may have no END at all (22:205 and
  22:391 in `example.g.vcf`). A genotype of `.` or `./.` is not `0/0`.
- **Phasing is per genotype.** `phased.vcf` contains both `|` and `/`
  genotypes, and a multiallelic site uses allele indexes `1`, `2`, ... for
  the ALT list in order. Missing values appear as `.` per field or `./.` for
  the whole genotype.
- **Symbolic and breakend ALTs need their declarations.** `<DUP>`, `<DEL>`,
  `<INV>` are defined by `##ALT` lines in `structuralvariants.vcf`; BND
  notation `t[chr12:203540[` in `breakpoint.vcf` is breakend syntax, not a
  literal sequence, and the first ALT here starts with lowercase `t`.
- **Bgzip is required for indexing.** `.vcf.bgz` and `.vcf.gz` files in this
  folder are BGZF, not plain gzip; uncompressed `ex2.vcf` has no tabix
  index, and `phased.vcf.idx` is an htsjdk TIDX sidecar rather than a tabix
  or CSI index. Only four of the 17 files have any index companion here.
- **The header defines the dictionary.** FILTER, INFO, FORMAT and ALT names
  must be declared in `##` lines for typed parsers; lines such as the huge
  `##GATKCommandLine.SelectVariants` in `NA12891.vcf` are metadata, not
  records.

## Sources

- [VCF format specification, VCFv4.4.pdf](https://samtools.github.io/hts-specs/VCFv4.4.pdf):
  header meta-lines, the eight fixed columns, INFO/FORMAT encoding, ALT
  symbolic and breakend alleles, phased genotypes and gVCF `END`/`<*>`
  conventions.
- [VCFv4.4 LaTeX source](https://github.com/samtools/hts-specs/blob/master/VCFv4.4.tex):
  exact wording for the column definitions and ALT allele syntax.
- [tabix documentation](https://www.htslib.org/doc/tabix.html): `.tbi`
  index format, BGZF requirements and column settings (`seq`, `beg`, `end`,
  meta character, skip).
- [bcftools documentation](https://www.htslib.org/doc/bcftools.html):
  VCF parsing, `bcftools view`, `-Oz`/bgzip output and CSI indexing.
- [htsjdk variant test resources](https://github.com/samtools/htsjdk/tree/master/src/test/resources/htsjdk/variant)
  and [htslib test data](https://github.com/samtools/htslib/tree/develop/test):
  origin of the example VCFs, `index.vcf`, `modhdr.vcf.gz` and the TIDX
  index companion.
- [bcftools test data](https://github.com/samtools/bcftools/tree/master/test):
  source of the gVCF-style examples.
