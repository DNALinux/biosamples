# GWAS

The IGV .GWAS format lists genome-wide association results as a simple
chromosome-position-p value table so that Manhattan-style tracks can be rendered.

**Files here (3):**

```text
README.md                                                         5.0 KB
smallp.gwas                                                       1.0 KB
unsorted.gwas                                                     0.5 KB
```

**Where they come from:** `smallp.gwas`, `unsorted.gwas` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** Format reference: IGV [GWAS documentation](https://software.broadinstitute.org/software/igv/GWAS).

## The format, line by line

A GWAS file has a header line and then one row per association. The header names four
required columns, case-insensitively, with aliases: `SNP` (`snp`, `rs`, `rsid`,
`rsnum`, `id`, `marker`, `markername`), `CHR` (`chr`, `chromosome`, `chr_id`), `BP`
(`bp`, `pos`, `position`, `chr_pos`) and `P` (`p`, `pval`, `p-value`, `pvalue`,
`p.value`). The columns may be in any order and extra columns are allowed; they appear
in the popup text. `smallp.gwas` is a 19-row file on chromosome 6, space-separated:

```text
SNP     CHR     BP      P
rs1233367       6       29622220        2.28235e-32
rs29228 6       29623739        0.931148124684
rs29228 6       29623739        1.70737e-89
rs3130250       6       29625001        7.18775027174e-05
rs2535260       6       29628883        0.00246256208471
```

`unsorted.gwas` is tab-delimited and out of order, with chromosomes in the order 13,
16, 10, 14, 5, 10, 1, 1, 21, ... and P values from `9E-10` down to `1E-30`:

```text
SNP	CHR	BP	P
rs3764147	13	43883789	1E-10
rs151181	16	28479196	2E-11
rs1250550	10	79300560	1E-30
rs4902642	14	68743482	2E-10
```

The column order is fixed only by the header names. P values are parsed as positive
numbers and transformed to -log10 for the Manhattan plot's Y axis; for example
`2.28235e-32` becomes about 31.64 and `1E-30` becomes 30. The parser accepts `NA` in the
P column and skips that row, and skips rows whose P is zero, negative or non-numeric
after logging a warning. It also special-cases `E` notation whose exponent is below
the representable double range, rather than letting it underflow to zero;
`smallp.gwas` itself reaches exponents such as `1.70737e-89` and `8.0006e-123`.

`smallp.gwas` has a duplicate `rs29228` row at the same position 29623739 with two
different P values, `0.931148124684` and `1.70737e-89`. Both rows are read; the parser
stores features in a list per chromosome and sorts that list by position when loading
finishes. That sort is why `unsorted.gwas` can be listed in arbitrary chromosome and
position order and still draw correctly.

IGV recognises the file formats by extension: `.linear`, `.logistic`, `.assoc`,
`.qassoc` and `.gwas`. A `.gwas` file without a header line fails to parse; the header
names are parsed to locate the four columns.

### Things a reader must cope with

- **Delimiter detection uses the header only.** If the header line contains a tab, IGV
  splits on tabs; otherwise it splits on runs of whitespace. `smallp.gwas` has a
  space-separated header and space-separated rows, while `unsorted.gwas` uses tabs; a
  header without tabs makes the parser accept whitespace, which also splits tabs.
- **Column names are aliases, not fixed positions.** `SNP CHR BP P` can appear in any
  order and with aliases such as `pos` or `p.value`. Extra columns are allowed and kept
  for popup text. A file with fewer than four header columns is rejected.
- **P values are transformed and filtered.** The plotted Y value is -log10(P); P must
  be a positive number or `NA`. `1E-10` is accepted, and values beyond double precision
  in `E` notation are handled explicitly. Zero, negative and non-numeric P values cause
  the row to be skipped with a warning.
- **Unsorted input is allowed.** `unsorted.gwas` is not sorted by chromosome or
  position: its 19 rows jump from chromosome 13 to 16 to 10 and so on. The reader sorts
  each chromosome's features by position at the end.
- **Duplicate SNPs are not collapsed.** `smallp.gwas` lists `rs29228` twice at BP
  29623739 with very different P values.
- **Header is mandatory.** The first line is parsed as column headings and must contain
  all four required fields; data rows have at least four tokens.

## Sources

- [IGV DataTracks documentation, GWAS section](https://igv.org/doc/desktop/FileFormats/DataTracks/):
  required columns, aliases, allowed extensions, -log10 transformation and extra
  columns in popups.
- [IGV GWAS user guide](https://igv.org/doc/desktop/UserGuide/tracks/gwas/): Manhattan
  plot display and data range.
- [IGV source `GWASParser.java`](https://github.com/igvteam/igv/blob/main/src/main/java/org/igv/gwas/GWASParser.java):
  header-based delimiter choice, column aliases, P value parsing and special handling
  of extreme `E` exponents.
- [IGV source `GWASData.java`](https://github.com/igvteam/igv/blob/main/src/main/java/org/igv/gwas/GWASData.java):
  sorting of features by position at the end of loading.
