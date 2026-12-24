# EMBL

The EMBL flat file is the ENA/EMBL-Bank record format: per-line tag prefixes (ID,
AC, DT, DE, FT feature table, SQ sequence…). Born with the EMBL Data Library in 1982, it
remains ENA's submission and exchange format and is used by the IMGT and SwissProt-derived
protein sub-databases; BioPerl/Biopython/BioRuby parse it directly.

**Files here (7):**

```text
A04195.imgt                                                       1.0 KB
AAA03323.embl                                                     4.2 KB
AE017046.embl                                                    29.3 KB
README.md                                                         9.1 KB
SC10H5.embl                                                      13.3 KB
U87107.embl                                                      16.4 KB
kipo_prt_sample.embl                                             17.7 KB
```

**Where they come from:** Six records (`A04195.imgt` IMGT variant, `AAA03323.embl`, `AE017046.embl`, `U87107.embl`, `SC10H5.embl`, `kipo_prt_sample.embl`) from [Biopython Tests/EMBL](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file. Format: [ENA flat file spec](https://ena-docs.readthedocs.io/en/latest/submit/general-guide/annotations.html).

## The format, token by token

An EMBL flat file is a record made of lines that each begin with a two-letter
tag. Lines starting with `XX` are blank section separators. The record starts
with `ID` and ends with `//`. `AE017046.embl` is 9609 bp, circular, and is the
same Yersinia pestis plasmid pPCP1 record as `genbank/NC_005816.gb`:

```text
ID   AE017046; SV 1; circular; genomic DNA; STD; PRO; 9609 BP.
XX
AC   AE017046;
XX
DT   12-MAR-2004 (Rel. 79, Created)
DT   14-NOV-2006 (Rel. 89, Last updated, Version 5)
XX
DE   Yersinia pestis biovar Microtus str. 91001 plasmid pPCP1, complete
DE   sequence.
XX
KW   .
XX
OS   Yersinia pestis biovar Microtus str. 91001
OC   Bacteria; Proteobacteria; Gammaproteobacteria; Enterobacteriales;
OC   Enterobacteriaceae; Yersinia.
OG   Plasmid pPCP1
XX
```

**ID** carries the accession, sequence version (`SV 1`), topology, molecule
type, date/status fields, division and length. The ID line format varies: old
`SC10H5.embl` has `ID   SC10H5 standard; DNA; PRO; 4870 BP.`; `U87107.embl` has
a separate `SV   U87107.1` line after `AC`; `AAA03323.embl` has no `AC` line
and starts with `PA   U01210.1` instead; the protein records in
`kipo_prt_sample.embl` use `PRT;` and `AA` (`ID   DI500001       STANDARD;      PRT;   111 AA.`);
and `A04195.imgt` uses the IMGT/LIGM variant
`ID   A04195 IMGT/LIGM annotation : by annotators; RNA; SYN; 51 BP.`.

**Header tags.** `AC` is the accession number, `DT` dates, `DE` description,
`KW` keywords, `OS`/`OC`/`OG`/`OX` organism, lineage, organelle and taxonomy
cross-reference, `RN`/`RP`/`RC`/`RX`/`RA`/`RT`/`RL` references, `CC` comments,
`SV` sequence version, and `DR` database cross-references. The same tag is
repeated on continuation lines and values wrap under the data column:
`OC   Eukaryota; Metazoa; Arthropoda; Hexapoda; ...` in `AAA03323.embl`.

**The feature table** starts with an `FH` header line and `FT` lines. A feature
key and location sit after `FT   `; qualifiers follow on lines that repeat `FT`
and are indented. This is a contiguous excerpt of `AE017046.embl`:

```text
FT   source          1..9609
FT                   /organism="Yersinia pestis biovar Microtus str. 91001"
FT                   /plasmid="pPCP1"
FT                   /strain="91001"
FT                   /mol_type="genomic DNA"
FT                   /note="biovar: Microtus"
FT                   /db_xref="taxon:229193"
FT   repeat_region   1..1954
FT                   /mobile_element="insertion sequence:IS100"
FT   gene            87..1109
FT                   /locus_tag="YP_pPCP01"
FT                   /old_locus_tag="pPCP01"
FT   CDS             87..1109
FT                   /codon_start=1
FT                   /transl_table=11
FT                   /locus_tag="YP_pPCP01"
FT                   /old_locus_tag="pPCP01"
FT                   /product="putative transposase"
```

Locations are 1-based and inclusive. Strands use `complement(...)` (for example
`complement(4815..5888)` in `AE017046.embl`); partial ends use `<` and `>`, as
in `complement(<1..327)` and `complement(4439..>4870)` in `SC10H5.embl`.
`AAA03323.embl` has a cross-record location,
`CDS             U01210.1:1212..2756`: the CDS is annotated on accession
U01210.1, not on the 1545 bp record that holds the feature. Feature keys here
include `source`, `CDS`, `gene`, `misc_feature`, `repeat_region`, `variation`
(`AE017046.embl`), `RBS` (`SC10H5.embl`), and the IMGT-specific `L-REGION` and
`INIT-CODON` in `A04195.imgt`.

**The sequence block** starts with `SQ` and its base counts, then sequence lines
of 60 characters in six groups of 10, with the running position right-aligned
at column 80:

```text
SQ   Sequence 9609 BP; 2792 A; 2250 C; 2099 G; 2468 T; 0 other;
     tgtaacgaac ggtgcaatag tgatccacac ccaacgcctg aaatcagatc cagggggtaa        60
     tctgctctcc tgattcagga gagtttatgg tcacttttga gacagttatg gaaattaaaa       120
     tcctgcacaa gcagggaatg agtagccggg cgattgccag agaactgggg atctcccgca       180
```

The `SQ` line has several vintages: `AE017046.embl` lists only `A`, `C`, `G`,
`T` and `other`; `AAA03323.embl` adds a CRC32 (`2371371509 CRC32`);
`kipo_prt_sample.embl` uses a hex CRC32 (`749F21BE CRC32`) for most records but
not all: its 7-aa record `DI500003` has `SQ   Sequence 7 AA;` with no CRC32, and
`A04195.imgt` also has no CRC32. Nucleotide sequences are lower-case; protein
sequences are upper-case (`kipo_prt_sample.embl` is 20 PRT records, including
one with `X` in the sequence). The last lines of its first record are:

```text
SQ   SEQUENCE   111 AA;  749F21BE CRC32;
     DVVMTQTPLS LPVSLGDQAS ISCRSSQSLV HRNGNTYLHW YLQKPGQSPK LLIYTVSNRF        60
     SGVPDRFSGS GSGTDFTLKI SRVEAEDLGL YFCSQSSHVP PTFGAGTKLE I                111
//
```

The IMGT variant `A04195.imgt` has a different feature vocabulary (`L-REGION`,
`INIT-CODON`, a bare `/partial` qualifier) and a 51 bp sequence:

```text
FT   L-REGION            10..51
FT                       /partial
FT                       /organism="Artificial sequence"
FT                       /product="Ig Lambda"
FT                       /translation="MQAVMTQESALTTS"
FT   INIT-CODON          10..12
XX
SQ   Sequence 51 BP; 15 A; 13 C; 10 G; 13 T; 0 other;
     gattgatcaa tgcaggctgt tatgactcag gaatctgcac tcaccacatc a                 51
```

The record ends with `//`. `kipo_prt_sample.embl` has 20 records; each `//` is
followed immediately by the next `ID` line with no blank line.

### Things a reader must cope with

- **`XX` lines and repeated tags.** `XX` marks a section break and is not a
  value line; continuation lines repeat the same tag (`DE`, `OC`, `FT`, `RA`,
  `RL`, ...) rather than being indented under a keyword. A parser must
  understand tags, not just line positions.
- **Feature line indentation.** `FT   key   location` starts the feature; a
  continuation line is `FT` followed by spaces and then a qualifier or wrapped
  qualifier text. In `AE017046.embl` the `/note="..."` value wraps over several
  `FT` lines and ends with a closing quote on a later line.
- **Old and variant ID blocks.** `AAA03323.embl` has no `AC` line and uses `PA`;
  `SC10H5.embl` has a short `ID` with `standard;`; `U87107.embl` has a separate
  `SV` line; `kipo_prt_sample.embl` mixes `STANDARD;` and `standard;` and
  irregular spacing (`ID   DI500003   standard; PRT;  7 AA.`); `A04195.imgt` is
  the IMGT variant with a prose `IMGT/LIGM annotation :` field. Do not assume
  fixed column positions on the `ID` line.
- **Sequence line width and case.** Sequence lines are fixed 80 characters:
  five leading spaces, 60 residues in 10-residue groups, and a right-aligned
  cumulative count. Nucleotide sequences are lower-case and protein sequences
  are upper-case.
- **Partial and cross-reference locations.** `SC10H5.embl` has partial
  coordinates (`<1`, `>4870`), and `AAA03323.embl` has a CDS located on another
  accession (`U01210.1:1212..2756`), not on the record's own coordinates.
- **Missing CRC32.** Some `SQ` lines carry a CRC32 and some do not; the checksum
  field is not mandatory in these files.
- **Cross-format duplicates.** `AE017046.embl` and `genbank/NC_005816.gb` hold
  the same 9609 bp plasmid sequence, and `A04195.imgt` has only 51 bp and uses
  IMGT feature keys, so generic EMBL readers should not expect standard INSDC
  keys.

## Sources

- [ENA Flat File Example](https://ena-docs.readthedocs.io/en/latest/submit/fileprep/flat-file-example.html):
  the EMBL/ENA flat file line tags, feature table, `SQ` block and `//`.
- [INSDC Feature Table](https://www.insdc.org/submitting-standards/feature-table/):
  feature keys, qualifiers and location syntax shared by ENA, GenBank and DDBJ.
- [ENA browser](https://www.ebi.ac.uk/ena/browser/home): access to ENA records
  and their flat-file downloads.
- [IMGT](https://www.imgt.org/): IMGT databases and the IMGT/LIGM
  annotation vocabulary used by `A04195.imgt`.
- [Biopython `Bio.SeqIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.html):
  the EMBL parser available through SeqIO.
