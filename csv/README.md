# CSV

Comma-separated values — the universal tabular exchange (RFC 4180) — used here for
small experimental result tables from the Python-for-biology course.

**Files here (6):**

```text
B1.csv                                                            0.1 KB
README.md                                                         3.8 KB
data.csv                                                          4.1 KB
fishbacteria.csv                                                  1.4 KB
fishdata.csv                                                      0.7 KB
test3.csv                                                         1.4 KB
```

**Where they come from:** `B1.csv`, `data.csv`, `fishbacteria.csv`, `fishdata.csv`, `test3.csv` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** Reference: [RFC 4180](https://www.rfc-editor.org/rfc/rfc4180.html).

## The format, field by field

CSV is a plain-text table: one record per line, fields separated by a delimiter, and
an optional first line of column names. RFC 4180 fixes comma as the separator, CRLF as
the row ending, and double quotes for fields that contain commas, quotes or newlines.
None of the five files here uses quotes, and all use LF endings instead of CRLF.

`B1.csv` is the simplest: three comma-separated columns and five data rows.

```text
MarkerID,LenAmp,MotifAmpForSeq
TKO001,119,AG(12)
TKO002,255,TC(16)
TKO003,121,AG(5)
TKO004,220,AG(9)
TKO005,238,TC(17)
```

`fishdata.csv` has 19 data rows and five fields (`index,PC1,PC2,feeds,species`). Text
fields such as `Mosquito larvae` and `Aquaculture feed` contain spaces but no commas,
so they need no quoting. `fishbacteria.csv` and `test3.csv` are byte-for-byte identical
(1,404 bytes each), with 48 data rows of an edge list:

```text
source,target,value,name_x,name_y
23,11,5,Acidobacteria,SVCP_H
23,11,3,Acidobacteria,SVCP_F
```

`data.csv` is the exception. Its extension is `.csv` but its fields are separated by
tab characters, not commas. It has 22 data rows and 7 fields, taken from a UniProt
mouse protein listing:

```text
Entry	Entry name	Status	Protein names	Gene names	Organism	Length
Q8R420	ABCA3_MOUSE	reviewed	ATP-binding cassette sub-family A member 3	Abca3	Mus musculus (Mouse)	1704
```

The first record holds the column names in all five files. Every file has the same
number of fields on every data line; no field contains its file's delimiter, a quote
or a newline, so naive splitting happens to work here. That is a property of these
samples, not a safe assumption for CSV in general. Five rows of `data.csv` do contain
commas inside the tab-separated protein-name field, which would need quoting if that
table were written with commas.

### Things a reader must cope with

- **Delimiter does not follow the extension.** `data.csv` is tab-separated and is
  misread by a comma-only parser; the other four are comma-separated. Check the first
  line for tabs before assuming CSV means commas.
- **No quoting, so embedded delimiters never appear.** RFC 4180 allows commas and line
  breaks inside quoted fields; none of these files exercises that rule, and none has a
  quote character at all.
- **Line endings are LF, not CRLF.** RFC 4180 calls for CRLF; all files here use `\n`
  only.
- **Duplicate content.** `fishbacteria.csv` and `test3.csv` are the same 1,404-byte
  table, so do not count them as two datasets.
- **Headers are data.** The first line is a header by convention, not by a separate
  marker; a reader that does not treat it as names will read `MarkerID` or `Entry` as
  a value.

## Sources

- [RFC 4180, Common Format and MIME Type for CSV Files](https://www.rfc-editor.org/rfc/rfc4180.html):
  comma delimiter, CRLF row endings, quoting and escaping rules, and the optional
  header line.
- [Py4Bio sample files](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples):
  origin of the five tables in this folder.
