# Cellosaurus

Cellosaurus is the reference cell-line knowledge resource (Bairoch/Swiss-IB, 2018–
); its plain-text record style (`ID`, `AC`, `DT`, `CC `, `RX`) mirrors the UniProt flat
file. Consumed by Bio.SeqIO's Cellosaurus parser and cross-linking tools.

**Files here (3):**

```text
README.md                                                         5.9 KB
cell_lines_1.txt                                                  1.0 KB
cell_lines_2.txt                                                  2.9 KB
```

**Where they come from:** `cell_lines_1.txt`, `cell_lines_2.txt` from [Biopython Tests/Cellosaurus](https://github.com/biopython/biopython/tree/master/Tests/Cellosaurus).

**Reference files:** Format reference: [Cellosaurus](https://web.expasy.org/cellosaurus/) documentation.

## The format, field by field

Cellosaurus is a flat text file organized like a UniProt entry. Every line starts
with a two-character field code, followed by three spaces, and the value begins at
column 6. A record ends with a line containing only `//`. This is the complete
record from `cell_lines_1.txt`:

```text
ID   #15310-LN
AC   CVCL_E548
SY   15310-LN; TER461; TER-461; Ter 461; TER479; TER-479; Ter 479; Extract 519
DR   dbMHC; 48439
DR   ECACC; 94050311
DR   IHW; IHW09326
DR   IPD-IMGT/HLA; 10074
DR   Wikidata; Q54398957
WW   http://pathology.ucla.edu/workfiles/360cx.pdf
WW   http://pathology.ucla.edu/workfiles/370cx.pdf
CC   Part of: 12th International Histocompatibility Workshop (12IHW) cell line panel.
CC   Population: Caucasian; French Canadian.
CC   HLA typing: A*03,25; B*37:01:01:01,47:01:01:03; C*06; DPA1*01; DPB1*04:01:01; DQA1*01:01:01:01,01:03:01; DQB1*05:01:01;06:03:01:02; DRB1*01:01:01,14:17; DRB3*01:01 (IPD-IMGT/HLA=10074).
CC   Transformant: NCBI_TaxID; 10376; Epstein-Barr virus (EBV).
CC   Derived from site: In situ; Peripheral blood; UBERON=UBERON_0000178.
CC   Cell type: B-cell; CL=CL_0000236.
OX   NCBI_TaxID=9606; ! Homo sapiens (Human)
SX   Female
AG   Age unspecified
CA   Transformed cell line
DT   Created: 22-10-12; Last updated: 30-01-24; Version: 18
//
```

The field codes present across the two files are:

| Code | Meaning | Example from the folder |
|---|---|---|
| `ID` | Primary cell-line name | `ID   XP3OS`, `ID   1-5c-4` |
| `AC` | Primary accession, `CVCL_` plus four characters | `AC   CVCL_3245` |
| `AS` | Secondary accession | `AS   CVCL_F511` |
| `SY` | Synonyms separated by semicolons | `SY   Clone 1-5c-4; Clone 1-5c-4 WKD of Chang Conjunctiva` |
| `DR` | Cross-reference database and ID | `DR   Coriell; GM04314` |
| `RX` | Literature or DOI reference | `RX   PubMed=832273;` |
| `WW` | Web address | `WW   https://iclac.org/wp-content/uploads/Cross-Contaminations_v12_distribution.xlsx` |
| `CC` | Free-text comment, often introduced by a subfield name and colon | `CC   Population: Japanese.` |
| `ST` | STR profile, one marker per line, plus optional source lines | `ST   CSF1PO: 10,11`, `ST   Amelogenin: X` |
| `DI` | Disease association | `DI   NCIt; C3965; Xeroderma pigmentosum, complementation group A` |
| `OX` | Organism taxon and comment | `OX   NCBI_TaxID=9606; ! Homo sapiens (Human)` |
| `HI` | Hierarchical link to another entry | `HI   CVCL_0030 ! HeLa` |
| `SX` | Sex | `SX   Female` |
| `AG` | Age | `AG   5Y`, `AG   30Y6M`, `AG   Age unspecified` |
| `CA` | Category | `CA   Cancer cell line`, `CA   Finite cell line` |
| `DT` | Creation date, update date and version | `DT   Created: 04-04-12; Last updated: 05-10-23; Version: 25` |

The folder has three records in total. `cell_lines_1.txt` holds one record,
`#15310-LN` (accession `CVCL_E548`). `cell_lines_2.txt` holds two records,
`XP3OS` (`CVCL_3245`) and `1-5c-4` (`CVCL_2260`). The second record in
`cell_lines_2.txt` exercises more fields than the first: it has `WW`, `RX`,
`ST`, `DI` and `HI` lines in addition to the fields seen above. Its `ST` block
runs from `ST   Amelogenin: X` through `ST   vWA: 16,18`, and the record also
contains `HI   CVCL_0030 ! HeLa`.

### Things a reader must cope with

- **Record boundaries are lines equal to `//`, not any `//`.** The `WW` lines
  contain URLs such as `http://pathology.ucla.edu/...` and
  `https://iclac.org/...`, so a naive search for `//` will split records in the
  wrong places. Split only on a complete line `//`.
- **The last terminator may lack a newline.** `cell_lines_2.txt` ends with `//`
  without a trailing newline, while `cell_lines_1.txt` has a newline after its
  `//`. Both files use LF line endings.
- **Fields are optional and repeatable.** `AS` appears only in the `XP3OS` record,
  `HI` only in `1-5c-4`, and `DR`, `RX`, `CC`, `ST` and `WW` repeat. Parse by field
  code, not by fixed line position within a record. Records follow one another
  immediately with no blank line.
- **The two-letter code is fixed width, but the value is free text.** `CC` lines
  hold semicolons and colons of their own (`Population: Caucasian; French
  Canadian.`), and `CC` subfields include `Problematic cell line:`, `Transformant:`,
  `Derived from site:`, `Cell type:`, `Omics:` and `Misspelling:`. Splitting a
  `CC` line on `;` blindly will break the text. `DR` uses `database; identifier`,
  `RX` uses `key=value;`, and `OX` uses `NCBI_TaxID=9606; ! comment`.
- **Identifiers are strings, not numbers.** Primary names can begin with `#`
  (`#15310-LN`), a digit and hyphen (`1-5c-4`), or letters (`XP3OS`).
- **Dates are DD-MM-YY.** The `DT` dates `22-10-12`, `30-01-24` and `05-10-23`
  are two-digit years; do not assume an ISO date order.

## Sources

- [Cellosaurus](https://www.cellosaurus.org/): the cell-line knowledge resource
  and its flat-file documentation.
- [Bairoch (2018), The Cellosaurus, a Cell-Line Knowledge Resource, J Biomol Tech](https://pubmed.ncbi.nlm.nih.gov/29805321/):
  the resource paper.
- [Biopython Tests/Cellosaurus](https://github.com/biopython/biopython/tree/master/Tests/Cellosaurus):
  the directory containing `cell_lines_1.txt` and `cell_lines_2.txt`.
