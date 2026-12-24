# UniProt flat file & XML

UniProtKB's flat-file format (the 'ID AC DT DE FT SQ' pipe record of Swiss-Prot/
TrEMBL) and its UniProt XML mirror describe curated protein entries. Swiss-Prot started in
1986 (Bairoch, Geneva); today UniProt is the reference protein database consumed by virtually
every annotation pipeline. Parsers: Bio.UniProt, BioPerl, the ebi/ebi-j parsers.

**Files here (12):**

```text
B1IXL9.txt                                                        3.8 KB
F2CXE6.txt                                                        3.3 KB
F2CXE6.xml                                                        6.3 KB
H2CNN8.txt                                                        2.1 KB
H2CNN8.xml                                                        3.7 KB
O23729.txt                                                        3.6 KB
P04439.txt                                                      150.9 KB
P60137.txt                                                        5.0 KB
Q9JJE1.xml                                                        6.4 KB
README.md                                                         9.1 KB
spfile.txt                                                        3.8 KB
uniprotrecord.xml                                                 1.4 KB
```

**Where they come from:** `B1IXL9.txt`, `spfile.txt`, `Q9JJE1.xml`, `uniprotrecord.xml` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); Swiss-Prot txt/xml entries (O23729, P04439, F2CXE6, H2CNN8, P60137) from [Biopython Tests/SwissProt](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** `F2CXE6.xml`/`H2CNN8.xml` are the XML twins of same-ID flat files — useful to compare the two representations. Format: [UniProtKB flat-file doc](https://web.expasy.org/docs/userman.html) and [UniProtXSD](https://www.uniprot.org/).

## The flat file, line by line

A UniProtKB flat file is a two-letter line-code format. Each line starts with a
code at column 1, followed by spaces; continuation lines repeat the code. The
entry ends with `//`. The start of `B1IXL9.txt`, a reviewed Swiss-Prot entry,
shows the main blocks:

```text
ID   6PGL_ECOLC              Reviewed;         331 AA.
AC   B1IXL9;
DT   20-MAY-2008, integrated into UniProtKB/Swiss-Prot.
DT   29-APR-2008, sequence version 1.
DT   05-JUL-2017, entry version 55.
DE   RecName: Full=6-phosphogluconolactonase {ECO:0000255|HAMAP-Rule:MF_01605};
DE            Short=6-P-gluconolactonase {ECO:0000255|HAMAP-Rule:MF_01605};
DE            EC=3.1.1.31 {ECO:0000255|HAMAP-Rule:MF_01605};
GN   Name=pgl {ECO:0000255|HAMAP-Rule:MF_01605};
GN   OrderedLocusNames=EcolC_2895;
OS   Escherichia coli (strain ATCC 8739 / DSM 1576 / Crooks).
OC   Bacteria; Proteobacteria; Gammaproteobacteria; Enterobacterales;
OC   Enterobacteriaceae; Escherichia.
OX   NCBI_TaxID=481805;
```

**ID** gives the mnemonic entry name, whether the entry is `Reviewed`
(Swiss-Prot, `B1IXL9.txt`) or `Unreviewed` (TrEMBL, `H2CNN8.txt` and
`F2CXE6.txt`), and the protein length in amino acids. **AC** holds the primary
accession and, on further `AC` lines, secondary accessions (`P04439.txt` has
many secondary accessions). **DT** gives the integration date, sequence version
and entry version. **DE** uses `RecName:` in reviewed entries and `SubName:` in
unreviewed entries, with `Full=`, `Short=`, `EC=` and `AltName=`. **GN** holds
gene names. **OS**, **OC**, **OG** and **OX** hold organism, lineage, organelle
and NCBI taxon ID.

The middle blocks are **RN/RP/RC/RX/RA/RT/RL** references, **CC** comments
(for example `CC   -!- FUNCTION: ...`), **DR** database cross-references, **PE**
protein-existence level (`PE   3: Inferred from homology;`, `PE   2: Evidence at
transcript level;`, `PE   4: Predicted;`), **KW** keywords, and **FT** features.
Evidence is embedded in braces, for example
`{ECO:0000255|HAMAP-Rule:MF_01605}`.

**FT** lines have a feature key, start, end and description, with qualifiers on
indented lines. The end of `B1IXL9.txt` shows features and the sequence block:

```text
FT   CHAIN         1    331       6-phosphogluconolactonase.
FT                                /FTId=PRO_1000088029.
FT   MOD_RES     287    287       N6-acetyllysine. {ECO:0000255|HAMAP-
FT                                Rule:MF_01605}.
SQ   SEQUENCE   331 AA;  36308 MW;  D731044CFCF31A8F CRC64;
     MKQTVYIASP ESQQIHVWNL NHEGALTLTQ VVDVPGQVQP MVVSPDKRYL YVGVRPEFRV
     LAYRIAPDDG ALTFAAESAL PGSPTHISTD HQGQFVFVGS YNAGNVSVTR LEDGLPVGVV
     DVVEGLDGCH SANISPDNRT LWVPALKQDR ICLFTVSDDG HLVAQDPAEV TTVEGAGPRH
     MVFHPNEQYA YCVNELNSSV DVWELKDPHG NIECVQTLDM MPENFSDTRW AADIHITPDG
```

Positions are 1-based and inclusive. `P04439.txt` (HLA-A, 365 aa) has 93
`VARIANT` features plus features of type `BINDING`, `CARBOHYD`, `CHAIN`,
`COMPBIAS`, `DISULFID`, `DOMAIN`, `HELIX`, `MOD_RES`, `MUTAGEN`, `REGION`,
`SIGNAL`, `STRAND`, `TOPO_DOM`, `TRANSMEM` and `VAR_SEQ`. `H2CNN8.txt` has two
`NON_TER` features and `DE   Flags: Fragment;`.

**SQ** starts the sequence block. It repeats the length, molecular weight and
CRC64 checksum, then gives the sequence in lines of 60 amino acids in groups of
10 (shown above for `B1IXL9.txt`). The sequence ends with `//`. `spfile.txt` is
byte-identical to `B1IXL9.txt`; they are the same entry under two names.

### The XML representation

`F2CXE6.xml`, `H2CNN8.xml`, `Q9JJE1.xml` and `uniprotrecord.xml` represent
UniProt entries in XML, in the `http://uniprot.org/uniprot` namespace. The root
is `<uniprot>`; one `<entry>` has an `accession`, a `name` (the mnemonic), a
`<protein>` block (`<recommendedName>` or `<submittedName>`), optional `<gene>`,
`<organism>` with `<lineage>`, `<reference>` blocks, `<comment>`,
`<dbReference>` elements, `<proteinExistence>`, `<keyword>`, `<feature>` and a
`<sequence>` element. `F2CXE6.xml` starts:

```xml
<entry dataset="TrEMBL" created="2011-05-31" modified="2015-01-07" version="17">
<accession>F2CXE6</accession>
<name>F2CXE6_HORVD</name>
<protein>
<submittedName>
<fullName evidence="3">Plasma membrane intrinsic protein</fullName>
</submittedName>
<submittedName>
<fullName evidence="2">Predicted protein</fullName>
</submittedName>
</protein>
```

The XML sequence element carries the same length, mass and checksum as the flat
file:

```xml
<sequence length="291" mass="30495" checksum="07E95E632BD020E9" modified="2011-05-31" version="1">
```

Compare `F2CXE6.txt`:
`SQ   SEQUENCE   291 AA;  30495 MW;  07E95E632BD020E9 CRC64;`. `H2CNN8.xml`
adds `fragment="single"` to `<sequence>`, matching `DE   Flags: Fragment;` in
`H2CNN8.txt`. `Q9JJE1.xml` is a full TrEMBL entry (`version="101"`), while
`uniprotrecord.xml` is an older, trimmed serialization of the same accession
(`version="35"`): it has the accession, organism, one UniGene `dbReference` and
the 393-aa sequence, but no `<name>`, `<protein>`, references, comments or
features. Do not treat every XML file here as a complete current record.

### Things a reader must cope with

- **Line-code blocks.** Flat-file blocks are identified by a two-letter code in
  columns 1-2; continuation lines repeat the same code (`OC`, `RA`, `RT`, `RL`,
  `DE`, `FT`). Qualifiers and evidence braces wrap across lines, so join
  continuation lines before splitting values.
- **Evidence style differs.** Flat files embed evidence inline in braces
  (`{ECO:0000313|EMBL:AEX14553.1}`); XML uses numeric `evidence="3"` attributes
  and separate `<evidence key="3" type="ECO:0000313">` elements.
- **Reviewed versus unreviewed.** Reviewed entries (`B1IXL9.txt`, `O23729.txt`,
  `P04439.txt`, `P60137.txt`) use `RecName`, curated `CC -!-` topics and
  Swiss-Prot DT text; unreviewed entries (`F2CXE6.txt`, `H2CNN8.txt`) use
  `SubName` and have `TrEMBL` in their XML `dataset`.
- **Duplicate names and stale XML.** `spfile.txt` is identical to `B1IXL9.txt`;
  `uniprotrecord.xml` is a reduced, older Q9JJE1 serialization whose content
  differs from `Q9JJE1.xml`.
- **XML formatting.** `F2CXE6.xml`, `H2CNN8.xml` and `Q9JJE1.xml` put one element
  per line with no indentation and use a single-quoted XML declaration; they end
  with a `<copyright>` element after `</entry>`. `uniprotrecord.xml` uses a
  double-quoted declaration, two-space indentation and has no `<copyright>`.
  Use an XML parser with namespace support, not line-based matching.
- **Sequence length and checksum.** The `SQ` line and XML `<sequence>` both
  carry length, mass (XML `mass`) and a 64-bit checksum (CRC64); these are a
  useful check that a conversion preserved the sequence. Not all files include
  every attribute: `uniprotrecord.xml` has `length` and `checksum` but no
  `mass`.

## Sources

- [UniProtKB user manual (flat file format)](https://web.expasy.org/docs/userman.html):
  the two-letter line codes, identifier lines, references, comments, features
  and sequence block.
- [UniProt flat file format](https://www.uniprot.org/help/flat_file_format):
  UniProtKB entry layout and examples.
- [UniProt XML schema](https://www.uniprot.org/help/uniprot_schema) and
  [uniprot.xsd](https://ftp.uniprot.org/pub/databases/uniprot/current_release/knowledgebase/complete/uniprot.xsd):
  the `<uniprot>` namespace, `<entry>`, `<sequence>` and other XML elements.
- [UniProtKB](https://www.uniprot.org/help/uniprotkb): reviewed (Swiss-Prot)
  and unreviewed (TrEMBL) entry sets.
