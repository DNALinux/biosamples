# GTF

GTF (Gene Transfer Format) is GFF2 with an Ensembl-defined gene/transcript id
convention (`gene_id`, `transcript_id` attributes). Made standard by Ensembl and GENCODE
releases around 2002, it remains the annotation input of splice-aware aligners and
transcript assemblers: STAR, HISAT2, StringTie, Cufflinks, featureCounts.

**Files here (4):**

```text
README.md                                                         5.8 KB
refGene.gtf                                                       0.7 KB
single_cds.gtf                                                    0.2 KB
transcript_id.gtf                                                 0.7 KB
```

**Where they come from:** Three small files (`refGene.gtf`, `single_cds.gtf`, `transcript_id.gtf`) from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** No index files included. Format description: [GENCODE GTF page](https://www.gencodegenes.org/pages/format.html) (based on Ensembl's 2010 GTF document).

## The format, nine columns

GTF is a nine-column, tab-delimited format derived from GFF2. Each line is one
feature, with attributes in the ninth column as `key "value";` pairs. This is
all of `refGene.gtf` (four lines, yeast chromosome `I`):

```text
I	protein_coding	exon	335	649	.	+	.	 gene_id "YAL069W"; transcript_id "YAL069W"; exon_number "1"; gene_name "YAL069W"; gene_biotype "protein_coding"; transcript_name "YAL069W"; exon_id "YAL069W.1";
I	protein_coding	CDS	335	646	.	+	0	 gene_id "YAL069W"; transcript_id "YAL069W"; exon_number "1"; gene_name "YAL069W"; gene_biotype "protein_coding"; transcript_name "YAL069W"; protein_id "YAL069W";
I	protein_coding	start_codon	335	337	.	+	0	 gene_id "YAL069W"; transcript_id "YAL069W"; exon_number "1"; gene_name "YAL069W"; gene_biotype "protein_coding"; transcript_name "YAL069W";
I	protein_coding	stop_codon	647	649	.	+	0	 gene_id "YAL069W"; transcript_id "YAL069W"; exon_number "1"; gene_name "YAL069W"; gene_biotype "protein_coding"; transcript_name "YAL069W";
```

The columns are: sequence name (`I`), source (`protein_coding`), feature type
(`exon`, `CDS`, `start_codon`, `stop_codon`), start (`335`), end (`649`), score
(`.`), strand (`+`), frame (`0` or `.`), and attributes. Coordinates are 1-based
and inclusive, so the exon 335 to 649 is 315 bases long, the CDS 335 to 646 is
312 bases (104 codons), the start codon is the three bases 335 to 337 and the
stop codon is 647 to 649. The strand is `+`. Frame is `.` on the exon and `0` on
the CDS and codon lines.

**Attributes.** The ninth column begins with the two mandatory keys `gene_id`
and `transcript_id`; extra keys follow. Each attribute is `key "value";`,
attributes are separated by a single space, and the list ends with a semicolon.
`refGene.gtf` has a leading space after the tab before `gene_id`, while
`single_cds.gtf` has no leading space and leaves a trailing space after the last
semicolon. All four feature lines in `refGene.gtf` carry the same `gene_id` and
`transcript_id` (`YAL069W`), and the `CDS` line adds `protein_id "YAL069W"`; the
`exon` line adds `exon_id "YAL069W.1"`. In GTF, lines with the same
`transcript_id` belong to one transcript.

`single_cds.gtf` is a single mouse (`mm9_ensGene`) CDS record with a numeric
score and two extra attributes:

```text
chr1	mm9_ensGene	CDS	134221530	134221650	0.000000	+	0	gene_id "ENSMUST00000072177"; transcript_id "ENSMUST00000072177"; foldChange "2.3483"; log2FoldChange "1.2316"; 
```

Its source is `mm9_ensGene`, its score is `0.000000` rather than `.`, and its
attributes include `foldChange` and `log2FoldChange` values. It has no exon,
start-codon or stop-codon lines.

`refGene.gtf` and `transcript_id.gtf` are byte-identical copies (same four
lines); neither file ends its last line with a newline.

### Things a reader must cope with

- **GTF is not GFF3.** Column 9 uses `key "value";` with spaces and semicolons,
  not GFF3 `key=value`; there is no `ID`/`Parent`, and `gene_id` and
  `transcript_id` are the required grouping keys. A GFF3 parser will not read
  these attributes directly.
- **1-based inclusive coordinates**, as in GFF; length is `end - start + 1`.
- **Frame versus phase.** Column 8 is `.` on non-CDS features here and `0` on
  CDS and codon features. GTF frame (also called phase by some tools) is 0, 1
  or 2 and describes the number of bases to skip before the next codon; GFF3
  uses a related but distinct phase definition.
- **Leading and trailing whitespace.** `refGene.gtf` has a space between the
  tab and `gene_id` on every line; `single_cds.gtf` has no leading space but a
  trailing space after the final `;`. Splitting on tab first and trimming the
  attribute field avoids surprises.
- **Extra attributes.** GTF allows arbitrary `key "value";` pairs, as
  `single_cds.gtf` shows with `foldChange` and `log2FoldChange`; do not assume
  only Ensembl/GENCODE keys appear. `score` may be `.` or numeric.
- **File naming.** The two identical files `refGene.gtf` and `transcript_id.gtf`
  are not two examples; `transcript_id.gtf` has the same content as
  `refGene.gtf`. `single_cds.gtf` uses a different source and chromosome naming
  (`chr1`, `mm9_ensGene`) from the yeast `I` records.
- **No header lines.** None of these three files has a `#` comment or directive
  line; every line is data. GTF comments, when present, start with `#`.

## Sources

- [GENCODE data format: GTF](https://www.gencodegenes.org/pages/data_format.html):
  the nine GTF columns, 1-based coordinates, phase values and mandatory
  `gene_id`/`transcript_id` attributes.
- [UCSC GTF format FAQ](https://genome.ucsc.edu/FAQ/FAQformat.html#format4):
  GTF as an extension of GFF2, the attribute list syntax and grouping by
  `transcript_id`.
- [Ensembl GFF/GTF upload documentation](https://www.ensembl.org/info/website/upload/gff.html):
  GFF/GTF column definitions and attribute conventions.
