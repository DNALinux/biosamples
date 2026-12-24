# GFF / GFF3

The General Feature Format (GFF) is a 9-column, tab-delimited text format for
annotations on a reference sequence: genes, mRNAs, exons, repeats, variants. Originated at
the Sanger Centre in 1997; version 2 was adopted by Ensembl, while GFF3 (2009 specification
at sequenceontology.org) is the current standard, with directives (`##gff-version 3`),
FASTA-embedded sections and phase semantics. Used by Ensembl/NCBI (RefSeq) for release
annotation, Apollo, JBrowse, gffread/gffcompare, GenomeTools and the Bio* libraries.

**Files here (8):**

```text
GCF_040556925.1_ASM4055692v1_genomic.gff                        364.4 KB
NC_009084.gff                                                     1.9 KB
README.md                                                        10.3 KB
TAIR10_GFF3_genes.gff.bz2                                        4.31 MB
canonical.eden.sorted.gff3                                        1.8 KB
gene.sorted.gff3                                                  4.8 KB
multi_line_feature.gff3                                           1.2 KB
utr.gff                                                           2.0 KB
```

**Where they come from:** `GCF_040556925.1_ASM4055692v1_genomic.gff` (RefSeq bacterial release) and bgzipped TAIR GFF3 seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); several GFF3 variants (`canonical.eden.sorted.gff3`, `multi_line_feature.gff3`…) from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** `TAIR10_GFF3_genes.gff.bz2` is the compressed whole-genome variant. Spec: [GFF3](https://github.com/The-Sequence-Ontology/Specifications/blob/master/gff3.md).

## The format, nine columns

A GFF3 file is tab-delimited plain text. Each feature is one line of nine
columns; lines starting with `#` are directives or comments.
`canonical.eden.sorted.gff3` is the Sequence Ontology example file (the original
`ctg123` landmark renamed to `chr1`) and shows the whole structure:

```text
##gff-version 3
##sequence-region chr1 1 1497228
##Sorted Sample file from http://www.sequenceontology.org/gff3.shtml  -- ctg123 changed to chr1
chr1	.	gene	1000	9000	.	+	.	 ID=gene00001;Name=EDEN
chr1	.	TF_binding_site	1000	1012	.	+	.	 ID=tfbs00001;Parent=gene00001
chr1	.	mRNA	1050	9000	.	+	.	 ID=mRNA00001;Parent=gene00001;Name=EDEN.1
chr1	.	mRNA	1050	9000	.	+	.	 ID=mRNA00002;Parent=gene00001;Name=EDEN.2
chr1	.	exon	1050	1500	.	+	.	 ID=exon00002;Parent=mRNA00001,mRNA00002
chr1	.	CDS	1201	1500	.	+	0	ID=cds00001;Parent=mRNA00001;Name=edenprotein.1
```

The nine columns are:

| # | Column | Example from `canonical.eden.sorted.gff3` |
|---|---|---|
| 1 | sequence ID (landmark) | `chr1` |
| 2 | source | `.` |
| 3 | feature type | `gene`, `mRNA`, `exon`, `CDS` |
| 4 | start, 1-based inclusive | `1000` |
| 5 | end, 1-based inclusive | `9000` |
| 6 | score | `.` |
| 7 | strand | `+` |
| 8 | phase (for CDS) | `0`, `1` or `.` |
| 9 | attributes | `ID=...;Parent=...;Name=...` |

Coordinates are 1-based and inclusive: the gene runs from base 1000 to base
9000, and the `TF_binding_site` from 1000 to 1012 (13 bases). Column 8 is `0`
or `1` on CDS lines and `.` on non-CDS lines. A feature that spans several
discontinuous lines keeps one ID: `cds00001` appears on four CDS lines
(`1201..1500`, `3000..3902`, `5000..5500`, `7000..7600`), each with the same
`ID=cds00001;Parent=mRNA00001`. Phases are `0` and `1`; `cds00003` and
`cds00004` start with phase `0` and use phase `1` on their later lines. The
`exon` and `CDS` lines list several parents separated by commas
(`Parent=mRNA00001,mRNA00002,mRNA00003`).

### The variants in the folder

**Directives and comments.** `NC_009084.gff` and
`GCF_040556925.1_ASM4055692v1_genomic.gff` come from NCBI's `annotwriter` and
carry `##gff-version 3`, `#!gff-spec-version 1.20` or `1.21`, `#!processor`,
`#!genome-build`, `#!annotation-date`, `#!annotation-source`,
`##sequence-region` and `##species` lines, and end with `###`. Both NCBI files
have a `region` feature covering the whole sequence, and `NC_009084.gff` uses
`RefSeq` as source throughout. This is the first part of `NC_009084.gff`:

```text
##gff-version 3
#!gff-spec-version 1.20
#!processor NCBI annotwriter
##sequence-region NC_009084.1 1 11302
##species http://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=400667
NC_009084.1	RefSeq	region	1	11302	.	+	.	ID=id0;Dbxref=taxon:400667,ATCC:17978;Is_circular=true;gbkey=Src;genome=plasmid;mol_type=genomic DNA;plasmid-name=pAB2;strain=ATCC 17978
NC_009084.1	RefSeq	gene	1	951	.	+	.	ID=gene0;Name=A1S_3472;Dbxref=GeneID:4916900;gbkey=Gene;locus_tag=A1S_3472
NC_009084.1	RefSeq	CDS	1	951	.	+	0	ID=cds0;Name=YP_001083095.1;Parent=gene0;Dbxref=Genbank:YP_001083095.1,GeneID:4916900;gbkey=CDS;product=DNA replication protein;protein_id=YP_001083095.1;transl_table=11
```

`GCF_040556925.1_ASM4055692v1_genomic.gff` has 1175 feature lines: 545 `gene`,
524 `CDS`, 42 `exon`, 21 `pseudogene`, 36 `tRNA`, 3 `rRNA` and one each of
`region`, `RNase_P_RNA`, `SRP_RNA` and `tmRNA`. Its source column is not all
`RefSeq`: 520 CDS lines use `Protein Homology`, 4 use `GeneMarkS-2+`, `tRNA`
lines and 36 exon lines use `tRNAscan-SE`, and the remaining RNA and exon lines
use `cmsearch`. Attributes carry `Dbxref=`, `Ontology_term=`, `inference=`,
`go_component=`, `go_function=`, `go_process=` and `gbkey=`. Spaces appear
inside values (`mol_type=genomic DNA`) and reserved characters are
percent-encoded: the file contains `%2C` 35 times and `%3B` 39 times (for
example inside `double strand cut%2C ATP-hydrolyzing`).

`gene.sorted.gff3` has `##gff-version 3` and a browser hint `##hide=gene`, with
source `MSU_osa1r7` and URL-encoded attribute text
(`Note=TBC%20domain%20containing%20protein%2C%20expressed`). Its CDS lines all
have `.` in the phase column, not `0`, `1` or `2`.

`TAIR10_GFF3_genes.gff.bz2` is bzip2-compressed (`BZh9` magic, not BGZF) and has
no `#` directive lines at all. It contains 197160 CDS, 215909 exon, 28775 gene,
35386 mRNA and 35386 protein features across `Chr1` to `Chr5`, `ChrC` and
`ChrM`. Feature types include `chromosome`, `protein`, `five_prime_UTR`,
`three_prime_UTR`, `ncRNA`, `miRNA`, `pseudogene` and
`transposable_element_gene`. All 197160 CDS attribute columns end with a
semicolon; gene, mRNA, exon, UTR and protein lines do not. `protein` lines use
`Derives_from=AT1G01010.1`, and CDS lines have two parents
(`Parent=AT1G01010.1,AT1G01010.1-Protein;`) with phases `0`, `1` and `2`.

**Multi-line features.** `multi_line_feature.gff3` has no `##gff-version` line.
It is a `cDNA_match` with one ID, `align_1291321`, on five lines on `chr1` and
the same five coordinates on `chr2`. The feature strand is `-` while the
`Target` attribute ends in `+`:

```text
chr1	assembler-sample_mydb_pasa.sqlite	cDNA_match	505890	505946	.	-	.	ID=align_1291321;Target=asmbl_202767 5112 5168 +
chr1	assembler-sample_mydb_pasa.sqlite	cDNA_match	516354	516357	.	-	.	ID=align_1291321;Target=asmbl_202767 5108 5111 +
```

**GFF2-style attributes.** `utr.gff` is from GeneDB and has no `##gff-version`
either. Its ninth column uses GFF2 grouping syntax, with a group name, quotes
and semicolons: `mRNA SPAC212.08c ; db_xref "PMID:21511999" ; systematic_id "SPAC212.08c" ; gene "SPAC212.08c" ;`.
Its feature types are `5'-UTR`, `CDS_parts`, `CDS` and `mRNA`, and the
`controlled_curation` attribute is a long quoted string with `|||` separators.

### Things a reader must cope with

- **Tab separation only.** GFF3 allows unescaped spaces in the attribute column
  (`mol_type=genomic DNA`, product descriptions), so split on tabs, never on
  spaces. The spec also says commas inside an attribute list separate multiple
  values (`Parent=A,B`).
- **1-based inclusive coordinates.** Start and end are 1-based and inclusive;
  the length of a feature is `end - start + 1`. This is the opposite convention
  from BED and BEDPE (0-based half-open).
- **A leading space in column 9.** In `canonical.eden.sorted.gff3` every
  attribute column starts with a space after the tab (`\t ID=...`), unlike the
  other GFF3 files here. Trim leading whitespace before parsing attributes.
- **Optional directives.** `TAIR10_GFF3_genes.gff.bz2`, `multi_line_feature.gff3`
  and `utr.gff` have no `##gff-version` header. `gene.sorted.gff3` has a
  nonstandard `##hide=gene` hint. `NC_009084.gff` and the GCF file end with
  `###`.
- **Parent/ID semantics.** A child line points to one or more parents with
  `Parent=...`; a multi-line feature repeats its `ID` on every line. Some CDS
  and exon lines have no `ID`, only `Parent` (as in `gene.sorted.gff3` and the
  TAIR file), while in TAIR a CDS has both the mRNA and the protein as parents;
  the `protein` feature uses `Derives_from`. Not every file orders parents
  before children, and `multi_line_feature.gff3` reuses one `ID` on two
  chromosomes.
- **Phase rules are not always followed.** Column 8 is for CDS features and the
  GFF3 spec requires 0, 1 or 2 for them; `gene.sorted.gff3` writes `.` for all
  CDS lines. `GCF_040556925.1_ASM4055692v1_genomic.gff` has only phase `0`;
  `TAIR10` has 0, 1 and 2; `canonical.eden.sorted.gff3` has 0 and 1.
- **Attribute syntax is version-dependent.** `utr.gff` uses GFF2
  `tag "value" ;` syntax and a group name, not GFF3 `tag=value`.
  `canonical.eden.sorted.gff3` has a leading space, `TAIR10` has trailing
  semicolons on every attribute column, and NCBI attributes use `Dbxref`,
  `gbkey`, `Ontology_term`, `go_component`, `go_function` and `go_process`.
- **Percent-encoding.** GFF3 escapes reserved characters in attributes
  (`%2C` for comma, `%3B` for semicolon, `%20` for space). Decode before using
  a value.
- **Compressed file.** `TAIR10_GFF3_genes.gff.bz2` is bzip2, not gzip or BGZF;
  decompress it with bzip2/bzcat before reading.

## Sources

- [GFF3 specification (Sequence Ontology)](https://github.com/The-Sequence-Ontology/Specifications/blob/master/gff3.md):
  the nine columns, 1-based coordinates, CDS phase, column 9 attributes,
  percent-encoding and multi-line feature rules.
- [NCBI GFF format documentation](https://www.ncbi.nlm.nih.gov/datasets/genome/GFF/):
  NCBI/RefSeq GFF3 files and their attribute conventions.
- [UCSC GFF format FAQ](https://genome.ucsc.edu/FAQ/FAQformat.html#format3):
  GFF as the Browser's GFF2-based format and its nine fields.
- [Ensembl GFF/GTF upload documentation](https://www.ensembl.org/info/website/upload/gff.html):
  GFF/GTF column definitions and attribute conventions.
