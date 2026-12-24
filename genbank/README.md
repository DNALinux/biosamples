# GenBank / GenPept

The GenBank flat file format is NCBI's classic record format: a LOCUS header block,
a feature table (source, CDS, gene…), then BASE COUNT and the ORIGIN sequence.
Created with the GenBank database in 1982 and shared (with ENA/EMBL and DDBJ) in the
INSDC consortium. GenPept (`.gp`) applies the same layout to protein records. Parsed by
every Bio* toolkit, Clustal Omega's input prep, SnapGene, Benchling, ApE…

**Files here (19):**

```text
BcrA.gp                                                           2.3 KB
EU851978.gbk                                                      5.0 KB
HM138502.gbk                                                      4.3 KB
KF527485.gbk                                                      4.6 KB
NC_000932.gb                                                    298.5 KB
NC_000932.gb.bgz                                                 90.1 KB
NC_005816.gb                                                     31.1 KB
NC_006581.gb                                                    674.1 KB
NC_012920.1.gbk                                                  68.9 KB
README.md                                                         9.8 KB
a19.gp                                                            2.2 KB
addgene-plasmid-11664-sequence-180430.gbk                        19.1 KB
casein.gb                                                        30.8 KB
cor6_6.gb                                                        14.6 KB
cor6_6.gb.bgz                                                     4.3 KB
pBAD30.gb                                                         8.6 KB
protein_refseq.gb                                                 2.1 KB
tls_KDHP01000000.gb                                               1.8 KB
tsa_acropora.gb                                                   2.2 KB
```

**Where they come from:** `NC_006581.gb`, `casein.gb`, `BcrA.gp`, `a19.gp` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); `NC_000932.gb` (chloroplast), `cor6_6.gb` (multiple records), `protein_refseq.gb`, `tsa_acropora.gb`, `tls…gb`, addgene plasmid files, `pBAD30.gb` (BioBrick plasmid) from [Biopython Tests/GenBank](https://github.com/biopython/biopython/tree/master/Tests); mt-genome `NC_012920.1.gbk` from [IGV testdata](https://github.com/igvteam/igv/tree/main/test/data).

**Reference files:** `NC_000932.gb.bgz` and `cor6_6.gb.bgz` are the bgzip-compressed variants. Format: [GenBank format spec](https://www.ncbi.nlm.nih.gov/Sitemap/samplerecord.html) in the NCBI handbook.

## The format, section by section

A GenBank record is a block of text that starts with `LOCUS` and ends with
`//`. Records can be concatenated in one file: `casein.gb` has 12, `cor6_6.gb`
has 6. Each section starts at column 1 with a keyword; continuation lines are
indented under the keyword. The start of `EU851978.gbk`, an influenza A HA gene
record, shows the header sections:

```text
LOCUS       EU851978                1698 bp    cRNA    linear   VRL 24-OCT-2008
DEFINITION  Influenza A virus (A/Wisconsin/36/2007(H1N1)) segment 4
            hemagglutinin (HA) gene, complete cds.
ACCESSION   EU851978
VERSION     EU851978.1  GI:193084886
KEYWORDS    .
SOURCE      Influenza A virus (A/Wisconsin/36/2007(H1N1))
  ORGANISM  Influenza A virus (A/Wisconsin/36/2007(H1N1))
            Viruses; ssRNA viruses; ssRNA negative-strand viruses;
            Orthomyxoviridae; Influenzavirus A.
```

**LOCUS** is the one-line summary: record name, length (`1698 bp`, or `aa` for
protein records), molecule type (`cRNA`), topology (`linear`), division (`VRL`)
and date. Its layout changes with the age and origin of the record:

```text
LOCUS       NC_005816               9609 bp    DNA     circular BCT 21-JUL-2008
LOCUS       ATCOR66M      513 bp    mRNA            PLN       02-MAR-1992
LOCUS       pBAD30       4923 bp    DNA   circular            
LOCUS       Exported                8596 bp ds-DNA     linear   SYN 18-MAY-2021
```

- `NC_005816.gb` has `circular` and division `BCT`.
- `cor6_6.gb` is a 1992 record with no topology field.
- `pBAD30.gb` has blank division and date fields.
- `addgene-plasmid-11664-sequence-180430.gbk` is a SnapGene export with
  `Exported` as the name and `ds-DNA` as the molecule type.
- `tls_KDHP01000000.gb` and `tsa_acropora.gb` put `rc` between the length and
  the molecule type (`3714 rc    DNA` and `126539 rc    RNA`).

**Header sections.** After `LOCUS` come `DEFINITION`, `ACCESSION`, `VERSION`
(with `GI:`), `DBLINK`, `KEYWORDS`, `SOURCE` and `ORGANISM` (with lineage),
`REFERENCE` blocks (`AUTHORS`, `TITLE`, `JOURNAL`, `PUBMED`), and `COMMENT`.
`NC_012920.1.gbk` also has an `ALIASES` line (`NC_012920,chrM,MT`). Protein
records use `aa` lengths and have `DBSOURCE` and `Protein`/`Region` features:
`a19.gp` and `protein_refseq.gb` are GenPept records of 103 and 182 aa.

**FEATURES** begins with `FEATURES             Location/Qualifiers`. A feature
line is indented five spaces, then the feature key and its location; qualifiers
continue on following lines indented further and start with `/`. This is the
CDS from `EU851978.gbk` (the translation continues on later lines):

```text
     CDS             1..1698
                     /gene="HA"
                     /codon_start=1
                     /product="hemagglutinin"
                     /protein_id="ACF10333.1"
                     /db_xref="GI:193084887"
                     /translation="MKVKLLVLLCTFTATYADTICIGYHANNSTDTVDTVLEKNVTVT
                     HSVNLLENSHNGKLCLLKGIAPLQLGNCSVAGWILGNPECELLISKESWSYIVEKPNP
```

Locations are 1-based and inclusive. `complement(...)` places a feature on the
reverse strand; `join(...)` and `order(...)` combine segments. `NC_000932.gb`
has `complement(join(97999..98793,69611..69724))` for `rps12`. The folder's
feature keys include `source`, `gene`, `CDS`, `mRNA`, `exon`, `intron`, `tRNA`,
`rRNA`, `repeat_region`, `variation`, `primer_bind`, `promoter`, `terminator`,
`rep_origin`, `ncRNA`, `LTR`, `enhancer`, `STS`, `D-loop`, `mat_peptide`,
`sig_peptide` and `Region`. `NC_012920.1.gbk` has 28 `STS` features, and
`NC_005816.gb` has 6 `variation` features. `tsa_acropora.gb` and
`tls_KDHP01000000.gb` do not end with standard feature rows: a top-level `TSA`
or `TLS` line gives an accession range
(`TSA         GHGH01000001-GHGH01126539`), and these two records have no `ORIGIN`
section.

**BASE COUNT** appears in older records, for example
`BASE COUNT      194 a     82 c    104 g    133 t` in `cor6_6.gb` and a similar
line in `pBAD30.gb`; newer NCBI records in the folder do not have it.

**ORIGIN** holds the sequence. Positions are 1-based and right-aligned, bases
are lowercase, in groups of 10, 60 per line for nucleotides:

```text
ORIGIN      
        1 atgaaagtaa aactactggt cctgttatgc acattcacag ctacatatgc agacacaata
```

Protein records use the same layout with amino-acid letters, also lowercase:
`a19.gp` starts with:
`        1 mghhhhhhhh hhssghiddd dkhmlemdst nvrsgmksrk kkpkttvidd dddcmtcsac`
The record ends with `//`. `casein.gb` puts a blank line between records;
`cor6_6.gb` puts the next `LOCUS` directly after `//`.

### Compressed copies and equivalent records

`NC_000932.gb.bgz` and `cor6_6.gb.bgz` are BGZF-compressed copies of the two
uncompressed files beside them. Their gzip headers carry the `BC` extra field
that marks BGZF, so they decompress with gzip-compatible tools, but they are
binary files and are not readable as text without decompression.

`NC_005816.gb`, `embl/AE017046.embl` and `fasta/NC_005816.fna` all describe
Yersinia pestis plasmid pPCP1 and contain the same 9609 bp sequence.

### Things a reader must cope with

- **Column layout and wrapping.** Section keywords are at column 1 and
  continuation lines are indented; do not re-flow before parsing. `ORIGIN`
  lines have a position number, then 10-base groups separated by spaces, and
  `//` closes the record. `pBAD30.gb` has trailing spaces on all 83 of its
  `ORIGIN` sequence lines, and its `ORIGIN` line is `ORIGIN` with no trailing
  spaces (NCBI records write `ORIGIN      ` with six trailing spaces).
- **Record separators.** `//` ends a record; a blank line after it is optional
  (`casein.gb` has one, `cor6_6.gb` does not). A file can hold many records.
- **Old and foreign layouts.** `cor6_6.gb` has 1992-era `LOCUS` lines without a
  topology field; `pBAD30.gb` has blank `SOURCE` and `ORGANISM` values, no
  division or date on `LOCUS`, Vector NTI `/vntifkey=` and `/label=` qualifiers,
  and a `COMMENT` naming Vector NTI. `addgene-plasmid-11664-sequence-180430.gbk`
  has `ACCESSION .` and `VERSION .`, SnapGene comments, and a `ds-DNA` molecule
  type. The standard qualifier names are not guaranteed.
- **Protein records.** GenPept entries use `aa` instead of `bp`, a protein
  `ORIGIN` block, and feature keys such as `Protein`, `Region`, `sig_peptide`,
  `mat_peptide` and `CDS` with `/coded_by`. Their sequence is amino-acid text,
  not DNA.
- **Records without sequence.** `tls_KDHP01000000.gb` and `tsa_acropora.gb`
  have `TLS`/`TSA` project lines and no `ORIGIN` block; a parser expecting
  `ORIGIN` will fail on them.
- **Compressed files.** `NC_000932.gb.bgz` and `cor6_6.gb.bgz` are binary BGZF;
  they are not plain GenBank text. Use bgzip/gzip to decompress.
- **Sequence case.** Bases and amino acids in the `ORIGIN` blocks are lowercase,
  while feature translations are uppercase.

## Sources

- [NCBI Sample GenBank Record](https://www.ncbi.nlm.nih.gov/Sitemap/samplerecord.html):
  the record layout, fixed-column sections, FEATURES, ORIGIN and `//` terminator.
- [NCBI GenBank](https://www.ncbi.nlm.nih.gov/genbank/): GenBank release and
  format documentation, including GenPept records.
- [INSDC Feature Table](https://www.insdc.org/submitting-standards/feature-table/):
  shared GenBank/ENA/DDBJ feature keys, qualifiers and location syntax.
- [Biopython `Bio.GenBank` documentation](https://biopython.org/docs/latest/api/Bio.GenBank.html):
  reader and writer for GenBank and GenPept flat files.
