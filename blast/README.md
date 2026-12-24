# BLAST output

This folder holds the result side of BLAST+: the NCBI_BlastOutput DTD XML
(`BLAST_output.xml`, `other.xml`, `sampleXblast.xml`), a saved HTML report
(`BLAST_output.html`) — the format NCBI's web BLAST emails/returns. Parsers: Bio.Blast.NCBI*
(legacy XML, 'D' HTML), bioperl, sra-tools' blast wrappers.

**Files here (5):**

```text
BLAST_output.html                                                15.6 KB
BLAST_output.xml                                                 18.0 KB
README.md                                                         8.9 KB
other.xml                                                       387.2 KB
sampleXblast.xml                                                  7.3 KB
```

**Where they come from:** Seeded entirely from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** `UniVec_Core` in `blastdb/` is the database queried to produce some of these outputs. Specs: NCBI_BlastOutput DTD (shipped with BLAST+).

## The format, XML and HTML

Three files are BLAST XML (`NCBI_BlastOutput.dtd`), one is the HTML rendering of
one of them. They are results for three different programs and databases:

| File | Program | Query | Database | Hits | HSPs |
|---|---|---|---|---|---|
| `BLAST_output.xml` | `blastp` (BLASTP 2.6.0+) | `gi|129295|sp|P01013|OVAX_CHICK`, 228 aa | `GP/9606.9558/RefSeq_protein` | 10 | 10 |
| `sampleXblast.xml` | `blastx` (BLASTX 2.6.0+) | `sample X`, 257 nt | `../db/swissprot` | 3 | 6 |
| `other.xml` | `blastn` (BLASTN 2.6.1+) | `AF165912.1`, 5485 bp | `nr` | 90 | 289 |
| `BLAST_output.html` | `blastp` (BLASTP 2.6.0+) | same as `BLAST_output.xml` | `GP/9606.9558/RefSeq_protein` | 10 | 10 |

Each XML file starts with the same doctype and a `BlastOutput` root with no XML
namespace:

```xml
<?xml version="1.0"?>
<!DOCTYPE BlastOutput PUBLIC "-//NCBI//NCBI BlastOutput/EN" "http://www.ncbi.nlm.nih.gov/dtd/NCBI_BlastOutput.dtd">
<BlastOutput>
  <BlastOutput_program>blastp</BlastOutput_program>
  <BlastOutput_version>BLASTP 2.6.0+</BlastOutput_version>
  <BlastOutput_reference>Stephen F. Altschul, Thomas L. Madden, Alejandro A. Sch&amp;auml;ffer, Jinghui Zhang, Zheng Zhang, Webb Miller, and David J. Lipman (1997), &quot;Gapped BLAST and PSI-BLAST: a new generation of protein database search programs&quot;, Nucleic Acids Res. 25:3389-3402.</BlastOutput_reference>
  <BlastOutput_db>GP/9606.9558/RefSeq_protein</BlastOutput_db>
  <BlastOutput_query-ID>Query_16172</BlastOutput_query-ID>
  <BlastOutput_query-def>gi|129295|sp|P01013|OVAX_CHICK GENE X PROTEIN (OVALBUMIN-RELATED)</BlastOutput_query-def>
  <BlastOutput_query-len>228</BlastOutput_query-len>
  <BlastOutput_param>
    <Parameters>
      <Parameters_matrix>BLOSUM62</Parameters_matrix>
      <Parameters_expect>1</Parameters_expect>
      <Parameters_gap-open>11</Parameters_gap-open>
      <Parameters_gap-extend>1</Parameters_gap-extend>
      <Parameters_filter>R -d repeatmasker/repeat_9606;F;</Parameters_filter>
    </Parameters>
  </BlastOutput_param>
```

A nucleotide search has different parameter elements. `other.xml` has
`Parameters_expect`, `Parameters_sc-match`, `Parameters_sc-mismatch`,
`Parameters_gap-open` and `Parameters_gap-extend`, and no matrix. Below the
parameters, `BlastOutput_iterations` contains one `Iteration` in these files;
each iteration repeats the query fields and holds `Iteration_hits`. Hits and
HSPs are nested:

```xml
<Hit>
  <Hit_num>1</Hit_num>
  <Hit_id>gi|767940201|ref|XP_011512980.1|</Hit_id>
  <Hit_def>PREDICTED: serpin B9 isoform X2 [Homo sapiens] &gt;gi|1034650527|ref|XP_016866431.1| PREDICTED: serpin B9 isoform X2 [Homo sapiens] &gt;gi|1034650529|ref|XP_016866432.1| PREDICTED: serpin B9 isoform X2 [Homo sapiens]</Hit_def>
  <Hit_accession>XP_011512980</Hit_accession>
  <Hit_len>325</Hit_len>
  <Hit_hsps>
    <Hsp>
      <Hsp_num>1</Hsp_num>
      <Hsp_bit-score>190.66</Hsp_bit-score>
      <Hsp_score>483</Hsp_score>
      <Hsp_evalue>3.89424e-59</Hsp_evalue>
      <Hsp_query-from>1</Hsp_query-from>
      <Hsp_query-to>228</Hsp_query-to>
      <Hsp_hit-from>92</Hsp_hit-from>
      <Hsp_hit-to>325</Hsp_hit-to>
      <Hsp_query-frame>0</Hsp_query-frame>
      <Hsp_hit-frame>0</Hsp_hit-frame>
      <Hsp_identity>99</Hsp_identity>
      <Hsp_positive>151</Hsp_positive>
      <Hsp_gaps>10</Hsp_gaps>
      <Hsp_align-len>236</Hsp_align-len>
      <Hsp_qseq>QIKDLLVSSSTDLDTTLVLVNAIYFKGMWKTAFNAEDTREMPFHVTKQESKPVQMMCMNN...</Hsp_qseq>
      <Hsp_hseq>KIEELLPGSSIDAETRLVLVNAIYFKGKWNEPFDETYTREMPFKINQEEQRPVQMMYQEA...</Hsp_hseq>
      <Hsp_midline>+I++LL  SS D +T LVLVNAIYFKG W   F+   TREMPF + ++E +PVQMM    ...</Hsp_midline>
    </Hsp>
  </Hit_hsps>
</Hit>
```

The `Hsp_qseq` and `Hsp_hseq` strings are the aligned query and subject with
`-` for gaps; `Hsp_midline` has `+` where residues are similar and spaces where
they differ. The three sequence strings above are cut with `...` for the
excerpt; in the file each is a single 236-character element. `Hit_def` is XML-escaped (`&gt;` for the `>` separating defline
aliases). `blastn` HSPs carry `Hsp_query-frame` and `Hsp_hit-frame` values of
`1` and `-1`; `blastx` HSPs here use query frames `2` and `3` and hit frame `0`.
The file ends with `Iteration_stat` holding database counts, lambda, K and
entropy.

`BLAST_output.html` is a saved HTML report generated from `BLAST_output.xml` by
an `XML2HTML` script, as its comment says:

```html
<HTML>
<TITLE>BLAST Search Results</TITLE>
<BODY BGCOLOR="#FFFFFF" LINK="#0000FF" VLINK="#660099" ALINK="#660099">
<!-- Generated from ../../samples/BLAST_output.xml by XML2HTML (Sebastian Bassi) -->
<PRE><b>blastp BLASTP 2.6.0+</b>
<b><a href="http://www.ncbi.nlm.nih.gov/entrez/query.fcgi?db=PubMed&cmd=Retrieve&list_uids=9254694&dopt=Citation">Reference</a>:</b>ltschul, Thomas L. Madden, Alejandro A. Sch&auml;ffer, Jinghui Zhang, Zheng Zhang, Webb Miller, and David J. Lipman (1997), "Gapped BLAST and PSI-BLAST: a new generation of protein database search programs", Nucleic Acids Res. 25:3389-3402.
```

The report has one `<PRE>` block for the header, summary and hit list, then one
`<PRE>` per HSP with `Query:`/`Sbjct:` blocks, and a final `<PRE>` with the
database summary.

### Things a reader must cope with

- **Three programs, three parameter sets.** Protein XML has
  `Parameters_matrix`, while `blastn` uses `Parameters_sc-match` and
  `Parameters_sc-mismatch`; `sampleXblast.xml` has `Parameters_expect` `1e-15`
  and `blastn` has `10`. Do not read parameters by fixed child position.
- **One hit can have several HSPs.** `sampleXblast.xml` has three hits and six
  HSPs (two per hit), with query frames `2` and `3` from translated searching.
  `other.xml` has 90 hits and 289 HSPs, with up to eight HSPs per hit
  (`Hsp_num` runs from 1 to 8). Iterate over all `Hsp` children; do not keep only
  the first.
- **`Hit_def` can hold several deflines joined by `&gt;`.** The first hit of
  `BLAST_output.xml` repeats the same protein isoform under three GI numbers.
  `Hit_id` is the first GI/defline; `Hit_accession` is the bare accession.
- **XML text is escaped, and one entity is double-escaped.** `Hit_def` uses
  `&gt;`; the reference in the XML contains `Sch&amp;auml;ffer`, which an XML
  parser decodes to the literal string `Sch&auml;ffer`, not to `Schäffer`.
- **HTML is not interchangeable with XML.** The HTML file has HTML markup,
  `<PRE>` blocks and Entrez links. It contains 13 opening `<PRE>` tags and only
  12 closing `</PRE>` tags (the first line opens `<PRE><b>...`), so it does not
  even balance as a fragment. Its reference text starts `ltschul` (the leading
  `S` is missing), and its footer swaps the labels: it prints
  `Number of letters in database: 80269` and
  `Number of sequences in database: 56216264`, while the top of the same HTML
  file says `80269 sequences; 56216264 total letters` and the XML has
  `<Statistics_db-num>80269</Statistics_db-num>` and
  `<Statistics_db-len>56216264</Statistics_db-len>`. Use the XML for data.
- **The XML DTD is external and the files have no namespace.** A parser that
  fetches the DTD over the network may fail offline; the elements are
  unprefixed. Long sequence elements can be thousands of characters on one
  line (`other.xml` has a 5485 bp alignment), so line-oriented parsing is
  fragile.
- **Iterations are a wrapper even for single-query searches.** All three XML
  files have `Iteration_iter-num` 1 and one `Iteration`; keep the loop so
  PSI-BLAST output with more iterations is not truncated.

## Sources

- [NCBI_BlastOutput DTD](https://www.ncbi.nlm.nih.gov/dtd/NCBI_BlastOutput.dtd):
  the document type used by `BLAST_output.xml`, `sampleXblast.xml` and
  `other.xml`.
- [BLAST Command Line Applications User Manual](https://www.ncbi.nlm.nih.gov/books/NBK279690/):
  BLAST+ usage and output format documentation.
- [BLAST Help](https://www.ncbi.nlm.nih.gov/books/NBK279684/): NCBI BLAST
  documentation and output descriptions.
- [Py4Bio samples](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples): the
  source directory for these BLAST output files.
