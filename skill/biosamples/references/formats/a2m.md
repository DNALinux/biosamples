# A2M

A2M ('alignment to model' — a HMM-flavoured alignment format) uses lowercase for
insert columns and uppercase/gap for match columns, so a master HMM's consensus can be
read straight off the column structure. Consumed by HMMER3 tools and by HH-suite
consensus builders; emitted by kalign and msaprobs too.

**Files here (3):**

```text
README.md                                                         4.1 KB
clustalw.a2m                                                      1.2 KB
kalign.a2m                                                        0.1 KB
```

**Where they come from:** `clustalw.a2m` and `kalign.a2m` from [Biopython Tests/Clustalw](https://github.com/biopython/biopython/tree/master/Tests/Clustalw).

**Reference files:** Format reference: HH-suite/HMMER a2m documentation (see the HHblits manual).

## The format, column by column

A2M is aligned FASTA with a column state. Each sequence has a `>` header line
and one or more rows of alignment characters; all sequences in a file have the
same number of columns. `kalign.a2m` is short enough to show whole:

```text
>Test1seq
GCTGGGGATGGAGAGGGAACAGAGT.T
>AT3G20900
GCTGGGGATGGAGAGGGAACAGAGTaG
```

Both rows are 27 columns. Columns 1 to 25 and column 27 are match columns:
their residues are uppercase (`A C G T`) in both sequences. Column 26 is an
insert column: `Test1seq` has `.` there and `AT3G20900` has lowercase `a`.
The symbols carry the column state:

| Symbol | Column state | Meaning |
|---|---|---|
| uppercase letter | match | residue aligned to a match state |
| lowercase letter | insert | residue aligned to an insert state |
| `-` | match | deletion (gap) in a match column |
| `.` | insert | gap aligned to an insertion |

So the dot is not interchangeable with the dash: `-` is a deletion in a match
column, while `.` is the gap that lets another sequence carry an insertion.
In `clustalw.a2m`, both rows are 601 columns long and the sequence rows are
wrapped at 100 characters. The first lines are:

```text
>gi|4959044|gb|AAD34209.1|AF069
MENSDSNDKGSDQSAAQRRSQMDRLDREEAFYQFVNNLSEEDYRLMRDNNLLGTPGESTEEELLRRLQQIKEGPPPQSPDENRAGESSDDVTNSDSIIDW
>gi|671626|emb|CAA85685.1|
---------MSPQTETKASVGFKAGVKEYKLTYYTPEYETKDTDILAAFRVTPQPG-----------------VPPEEAGAAVAAESSTGT---------
```

The second sequence opens with nine `-` characters, a deletion in match
columns. The file has 128 columns containing `-`, all in match columns, and
one insert column near the end. The last 45 columns of the two rows are:

```text
DKLRKLPCSHEFHVHCIDRWLSE.NSTCPICRRAVLSSGNRESVV
---RDLAAEGNAIIREACKWSPElAAACEVWKEIKFEFPAMD---
```

HH-suite's `reformat.pl` states the same rules: "inserts: lower case, matches:
upper case, deletes: '-', gaps aligned to inserts: '.'". It also lists A3M, a
variant in which gaps aligned to inserts may be omitted.

### Things a reader must cope with

- **Wrapped rows.** `clustalw.a2m` wraps each row at 100 characters, with a
  final short line, while `kalign.a2m` has one 27-character row per sequence.
  Concatenate rows until the next `>` or EOF.
- **Two kinds of gap.** A reader that maps every `.` and `-` to the same gap
  loses the column state. Uppercase or `-` marks a match column; lowercase or
  `.` marks an insert column.
- **Odd names.** Headers are otherwise plain FASTA headers; the second name in
  `clustalw.a2m` ends with a literal `|` (`gi|671626|emb|CAA85685.1|`), and
  `kalign.a2m` uses short names (`Test1seq`, `AT3G20900`). Nothing in the
  format says names were not cut.
- **One file, one alignment.** These files hold a single alignment each; there
  is no sequence-count header, so a reader stops at the next unknown `>` or at
  end of file.

## Sources

- [Biopython `Bio.Align.a2m` documentation](https://biopython.org/docs/latest/api/Bio.Align.a2m.html):
  match and deletion columns, insert columns with lowercase letters and
  periods, and the reader and writer behaviour in Biopython.
- [HH-suite `scripts/reformat.pl`](https://github.com/SoedingLab/hh-suite/blob/master/scripts/reformat.pl):
  the format summary quoted above, including the A3M variant.
- [HH-suite repository](https://github.com/SoedingLab/hh-suite): the HH-suite
  tools named in the introduction.
