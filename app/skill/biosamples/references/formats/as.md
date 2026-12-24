# AutoSQL

.as files declare, in a small SQL-like language written by Jim Kent, the EXTRA
columns of a BigBed/BigWig track — the schema that lets `bigBedInfo`/`bigBedToBed` and the
browsers know what a `bigGenePred` or `narrowPeak` record means. They ship alongside
bigBed data on the UCSC genome browser.

**Files here (4):**

```text
README.md                                                         5.4 KB
bed12.as                                                          0.8 KB
bed3.as                                                           0.2 KB
bigPsl.as                                                         2.0 KB
```

**Where they come from:** `bed12.as`, `bed3.as`, `bigPsl.as` from [Biopython Tests/Blat](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** These are themselves the reference schemas used with the bigBed files in `bigbed/` (the `bigPsl.bb` file there uses `bigPsl.as` here). Language: UCSC autoSQL docs.

## The format, field by field

An autoSQL file is a table declaration followed by a parenthesized list of fields. The
table name and a documentation string come first, then each field has a type, a name, a
semicolon and a quoted description. `bed3.as` is the whole language in six lines:

```text
table bed
"Browser Extensible Data"
(
   string chrom;         "Reference sequence chromosome or scaffold"
   uint   chromStart;    "Start position in chromosome"
   uint   chromEnd;      "End position in chromosome"
)
```

`bed12.as` declares the same `table bed` with 12 fields, including the variable-length
arrays that BED12 needs:

```text
   string          chrom;          "Reference sequence chromosome or scaffold"
   uint            chromStart;     "Start position in chromosome"
   ...
   uint            reserved;       "Used as itemRgb as of 2004-11-22"
   int             blockCount;     "Number of blocks"
   int[blockCount] blockSizes;     "Comma separated list of block sizes"
   int[blockCount] chromStarts;    "Start positions relative to chromStart"
```

`bigPsl.as` shows the wider set of types used by psl-style tracks: `char[1] strand`,
fixed `uint` and `int`, `int[blockCount]` arrays, `lstring oSequence`, and columns such
as `oChromStarts` whose length is tied to the earlier `blockCount`. It declares
`table bigPsl` with 25 fields, starting with the 12 BED12 columns and ending with
`seqType`.

| Type in these files | Meaning |
|---|---|
| `string` | variable-length text |
| `lstring` | variable-length text (long byte string in Kent's generated SQL) |
| `uint`, `int` | 32-bit unsigned or signed integer |
| `char[1]` | fixed one-character field, here strand |
| `int[blockCount]` | array whose length is another field in the same record |
| `float` | single-precision number, used in `bigNarrowPeak`'s embedded schema |

The bigBed files carry the same declarations in their headers. `bed12.bb` embeds a
schema beginning `table bed` that ends with the same `int[blockCount]` fields as
`bed12.as`; `bigbedtest.bb` embeds the 6-field `table bed`; `bigNarrowPeak.bb` embeds
`table narrowPeak` with `float signalValue`, `float pValue`, `float qValue` and
`int peak`; `bigGenePred.bb` embeds `table bigCat`; `bigChain.bb` embeds
`table bigChain`; `chromAlias.bb` embeds `table chromAlias`. The embedded copy is
NUL-terminated and starts at the bigBed header's `autoSqlOffset`; the byte length is not
stored, so a reader scans to the NUL. Whitespace and indentation in the embedded copy
need not match the `.as` file byte for byte: `bed12.as` and the schema inside
`bed12.bb` use different spacing for the same field names.

### Things a reader must cope with

- **Table name is not the file name.** `bed3.as` and `bed12.as` both declare
  `table bed`. `bigGenePred.bb` embeds `table bigCat`. A consumer that expects the table
  name to match a BED variant name will misclassify these.
- **Array lengths refer to earlier fields.** `int[blockCount] blockSizes` and
  `int[blockCount] chromStarts` depend on `blockCount` appearing before them.
  `bigPsl.as` adds `int[blockCount] oChromStarts`, reusing the same `blockCount`.
- **`string` and `lstring` differ.** In Kent's autoSQL, `string` maps to a short C
  string and `lstring` to a long byte string (`longblob` in SQL). `bigPsl.as` uses
  `lstring oSequence`; the bigGenePred schema uses several `lstring` columns.
- **`char[1]` is a fixed-width one-character field**, not a string pointer. `strand` is
  declared this way in `bed12.as` and `bigPsl.as`.
- **The `.as` file is a schema, not a data file.** It declares column order and types;
  it does not state the number of records. In a bigBed header the matching numbers are
  `fieldCount` and `definedFieldCount`, which count all columns and the BED-standard
  ones respectively.

## Sources

- [Kent autoSQL documentation (`src/hg/autoSql/autoSql.doc`)](https://github.com/ucscGenomeBrowser/kent/blob/master/src/hg/autoSql/autoSql.doc):
  the table declaration syntax, field types including `lstring` and `char[N]`, and the
  generated SQL/C mapping.
- [UCSC BigBed help page](https://genome.ucsc.edu/goldenPath/help/bigBed.html): how
  autoSQL schemas are supplied to `bedToBigBed` and embedded in bigBed files.
- [Kent source `src/inc/bbiFile.h`](https://github.com/ucscGenomeBrowser/kent/blob/master/src/inc/bbiFile.h):
  `autoSqlOffset`, `fieldCount` and `definedFieldCount` in the bigBed header.
- The schema files themselves in this folder (`bed3.as`, `bed12.as`, `bigPsl.as`) and
  the embedded schemas of the bigBed files in `bigbed/` are the excerpts quoted above.
