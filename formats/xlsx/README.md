# XLSX

Office Open XML spreadsheet (Microsoft ECMA-376, 2007) — used here for a small
sample experiment metadata workbook, a common way sequencing cores deliver sample sheets.
Libraries: openpyxl, pandas, readxl.

**Files here (2):**

```text
README.md                                                         4.9 KB
sampledata.xlsx                                                   5.5 KB
```

**Where they come from:** `sampledata.xlsx` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** Specification: [ECMA-376](https://www.ecma-international.org/publications-and-standards/standards/ecma-376/).

## The format, inside the zip

An `.xlsx` file is a ZIP archive of XML parts, not a single XML document.
`sampledata.xlsx` is 5,650 bytes and begins with the ZIP local-file signature
`PK\x03\x04`:

```text
00000000: 504b 0304 1400 0808 0800 292e b84a 0000  PK........)..J..
00000010: 0000 0000 0000 0000 0000 0b00 0000 5f72  .............._r
00000020: 656c 732f 2e72 656c 73ad 92cf 4a03 3110  els/.rels...J.1.
```

`unzip -l` lists 9 parts, all deflated:

```text
Archive:  sampledata.xlsx
  Length      Date    Time    Name
-------          ---------- -----   ----
    571  05-24-2017 05:49   _rels/.rels
    380  05-24-2017 05:49   docProps/app.xml
    650  05-24-2017 05:49   docProps/core.xml
    549  05-24-2017 05:49   xl/_rels/workbook.xml.rels
    903  05-24-2017 05:49   xl/workbook.xml
   4583  05-24-2017 05:49   xl/styles.xml
   8289  05-24-2017 05:49   xl/worksheets/sheet1.xml
   1431  05-24-2017 05:49   xl/sharedStrings.xml
   1111  05-24-2017 05:49   [Content_Types].xml
```

The parts refer to each other by relationship IDs. `_rels/.rels` points to
`xl/workbook.xml` (the workbook), `docProps/core.xml` (title and timestamps) and
`docProps/app.xml` (the producing application, `LibreOffice/5.1.6.2`).
`xl/workbook.xml` names the single sheet `epitope_table_export_1495600593` and gives
it relationship `rId2`; `xl/_rels/workbook.xml.rels` maps `rId2` to
`worksheets/sheet1.xml`, `rId1` to `styles.xml` and `rId3` to `sharedStrings.xml`.

Cell values in `xl/worksheets/sheet1.xml` use A1 references. Strings are stored once
in `xl/sharedStrings.xml` and referenced by index (`t="s"`); numbers carry `t="n"` and
their value directly:

```xml
<row r="2" customFormat="false" ht="12.8" hidden="false" customHeight="false" outlineLevel="0" collapsed="false"><c r="A2" s="0" t="n"><v>6273</v></c><c r="B2" s="0" t="s"><v>5</v></c><c r="C2" s="0" t="s"><v>6</v></c><c r="D2" s="0" t="n"><v>379</v></c><c r="E2" s="0" t="n"><v>387</v></c></row>
```

Row 1 has the same form with five `t="s"` cells referencing shared string indices 0
to 4 for the headers.

Index 0 in `sharedStrings.xml` is `Epitope ID`, index 1 is `Object Type`, index 5 is
`Linear peptide` and index 6 is `CGAELNHFL`. The shared string table has `count="47"`
references and `uniqueCount="27"` strings. The sheet dimension is `A1:E22`: 22 rows
including the header, with 5 columns. A2 is 6273, B2 is `Linear peptide`, C2 is
`CGAELNHFL`, D2 is 379 and E2 is 387; the first peptide spans positions 379 to 387.

### Things a reader must cope with

- **It is a zip, not text.** A CSV reader sees binary; open the archive, find the
  sheet by walking the relationship files, and then parse the XML.
- **Strings are indirect.** Every `t="s"` cell holds an integer into
  `sharedStrings.xml`; printing `<v>5</v>` gives `5`, not `Linear peptide`. The shared
  string table also has `xml:space="preserve"` on its `<t>` elements.
- **Sparse cells.** Only 96 cells exist for 22 rows and 5 columns: columns A, B and C
  appear on all 22 rows, while D and E appear on only 15. Rows such as 4, 5, 6, 7, 8,
  9 and 12 stop after column C. A reader must use the cell reference (`D4`, `E4`)
  rather than assuming every row has five child elements.
- **Namespaces and prefixes.** The XML elements are in
  `http://schemas.openxmlformats.org/spreadsheetml/2006/main`; relationship attributes
  use the `r:` namespace. Parse by namespace, not by local tag name alone if other
  parts are added.
- **No dates or formulas here.** The workbook contains only shared strings and plain
  numbers; formulas (`<f>`), date serial numbers and style-based formats would need
  extra handling.
- **Producer metadata.** `docProps/app.xml` says LibreOffice 5.1.6.2 and
  `docProps/core.xml` records the modification time `2017-05-23T22:49:18Z`, so this
  workbook was not written by Excel.

## Sources

- [ECMA-376, Office Open XML File Formats](https://www.ecma-international.org/publications-and-standards/standards/ecma-376/):
  the SpreadsheetML package, shared string table, styles and worksheet XML.
- [MS-XLSX, Office Open XML SpreadsheetML File Format](https://learn.microsoft.com/en-us/openspecs/office_standards/ms-xlsx/):
  Microsoft's implementation notes for the same parts.
- [Py4Bio sample files](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples):
  origin of `sampledata.xlsx`.
