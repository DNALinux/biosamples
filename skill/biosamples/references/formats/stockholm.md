# Stockholm

Stockholm is the alignment format of the Pfam and Rfam databases and the HMMER3
'--cpu' text MSA: `#=GF`/`#=GC`/`#=GS` annotation lines (Pfam families, reference
annotations, per-sequence metadata) plus aligned blocks in blocks-of-5 style. Also the
native input of hmmbuild's MSA consumption.

**Files here (5):**

```text
README.md                                                         6.8 KB
cath1.sth                                                         0.7 KB
example.sth                                                       1.3 KB
globins45.ali                                                    15.8 KB
pfam1.seed.txt                                                    1.8 KB
```

**Where they come from:** Files from [Biopython Tests/Stockholm](https://github.com/biopython/biopython/tree/master/Tests) (`example.sth`, `cath1.sth`…, and Pfam seed alignments as `pfam*seed.txt`), plus `globins45.ali` (an HMMER MSA) now placed in `hmmer/`.

**Reference files:** Spec: the HMMER manual's [Stockholm](http://eddylab.org/software/hmmer/) section and the Pfam/Rfam alignment page.

## The format, records and annotations

A Stockholm file starts with the line `# STOCKHOLM 1.0` and ends with `//`.
Alignment data and annotations are interleaved in the body. The excerpt below
is the end of `example.sth`, starting at the sequence count and running to the
terminator:

```text
#=GF SQ   3
#=GS CRN_DROME/191-222     AC P17886.2
#=GS CLF1_SCHPO/185-216    AC P87312.1
#=GS CLF1_SCHPO/185-216    DR PDB; 3JB9 R; 185-216;
#=GS O16376_CAEEL/201-233  AC O16376.2
CRN_DROME/191-222                KEIDRAREIYERFVYVH.PDVKNWIKFARFEES
CLF1_SCHPO/185-216               HENERARGIYERFVVVH.PEVTNWLRWARFEEE
#=GR CLF1_SCHPO/185-216    SS    --HHHHHHHHHHHHHHS.--HHHHHHHHHHHHH
O16376_CAEEL/201-233             KEIDRARSVYQRFLHVHGINVQNWIKYAKFEER
#=GC SS_cons                     --HHHHHHHHHHHHHHS.--HHHHHHHHHHHHH
#=GC seq_cons                    KEIDRARuIYERFVaVH.P-VpNWIKaARFEEc
//
```

Lines starting with `#=GF` carry file-level metadata: `ID`, `AC`, `DE`,
`AU`, `SE`, `GA`, `TC`, `NC`, `BM`, `SM`, `TP`, `CL`, `DR`, `CC`, `SQ`, and
reference fields `RN`, `RM`, `RT`, `RA`, `RL`. `example.sth` has 23 `#=GF`
lines and says `#=GF SQ   3`, matching its three sequence lines.
`pfam1.seed.txt` has the same Pfam-style header (`#=GF ID 120_Rick_ant`,
`#=GF AC PF12574.10`, `#=GF SQ 2`) and `cath1.sth` is a CATH FunFam record
(`#=GF ID 3.30.160.60/FF/004774`, `#=GF TP FunFam`, `#=GF SQ 1`).

`#=GS` lines hold per-sequence metadata in the form
`#=GS sequence-name tag value`. They may appear before the aligned sequences;
`example.sth` uses `AC` and `DR`, while `cath1.sth` also uses `OS` (organism)
and `DE` (description), as in:

```text
#=GS L7MZX4/382-398  OS Anolis carolinensis
```

`#=GR` lines annotate one sequence's residues, with the form
`#=GR sequence-name feature annotation`. In `example.sth`,
`CLF1_SCHPO/185-216` has an `SS` line of 33 structural characters matching
its 33-residue row. `globins45.ali` has a `PP` line after each of its 45
sequences.

`#=GC` lines annotate columns of the whole alignment. `#=GC SS_cons` mirrors
the `#=GR ... SS` annotation, `#=GC seq_cons` is a consensus sequence,
`cath1.sth` has `#=GC scorecons` plus threshold lines `scorecons_70`,
`scorecons_80` and `scorecons_90` made of digits and underscores, and
`globins45.ali` has `#=GC PP_cons` and `#=GC RF`. The `#=GC` and `#=GR`
annotations have the same width as the aligned sequences (33 columns in
`example.sth`, 240 in `pfam1.seed.txt`, 18 in `cath1.sth`, 156 in
`globins45.ali`).

Sequence lines have a sequence name, padding, and the aligned row. The name
field is not fixed across files: the body begins at character offset 24 in
`cath1.sth`, 33 in `example.sth` and `pfam1.seed.txt`, and 19 in
`globins45.ali`. Names can include coordinate ranges after a slash, such as
`CRN_DROME/191-222` and `L7MZX4/382-398`. Gaps differ by file: `example.sth`
and `pfam1.seed.txt` use `.`; `cath1.sth` uses `-`; `globins45.ali` contains
both `.` and `-`.

`globins45.ali` is an HMMER alignment and has some extra features: it has no
`#=GF` lines and no `#=GF SQ`, starts with a blank line after
`# STOCKHOLM 1.0`, and has 45 sequences in 156 columns, each followed by a
`#=GR ... PP` line. Its final two column annotations are `#=GC PP_cons` and
`#=GC RF`. The `RF` line uses `x` for match columns and `.` for insert
columns, and all 59 lowercase residues in the sequence rows fall in columns
where `RF` is `.`. The `PP` and `PP_cons` lines use `*`, `.` and digits.

### Things a reader must cope with

- **Annotation lines look like sequences.** `#=GF`, `#=GS`, `#=GR` and `#=GC`
  start with `#` and must be separated from the aligned sequences by their
  two-letter tag; a reader that only checks whether a line begins with `#` or
  not will misread them.
- **Names contain punctuation.** Names can include `/start-end` ranges, as
  in `L7MZX4/382-398`, or underscores, as in `HBA2_GALCR`; split off the
  first whitespace-delimited token, not on `/`.
- **The name column is not fixed.** The text columns start at 19, 24 or 33
  depending on the file; use whitespace-separated fields or the file's own
  column offset, not a hard-coded column.
- **Both `.` and `-` appear as gaps.** `cath1.sth` uses `-`, the Pfam and
  HAT files use `.`, and `globins45.ali` uses both. Do not treat only one as a
  gap.
- **Optional metadata.** `globins45.ali` has no `#=GF` lines at all, and
  `#=GR`/`#=GC` lines are absent from some files. Do not require them, and do
  not assume `#=GF SQ` is present.
- **Blank lines inside the format.** `globins45.ali` has an empty line right
  after the `# STOCKHOLM 1.0` header; blank lines are not significant.
- **`RF` dots are not sequence gaps.** In `globins45.ali`, `.` in `#=GC RF`
  marks an insert column, while `.` in a sequence row is a gap; the same
  character means different things on an annotation line and a sequence line.
- **Case in annotations differs from residues.** `#=GC seq_cons` in
  `example.sth` and `pfam1.seed.txt` contains lowercase letters mixed with
  uppercase (for example `KEIDRARuIYERFVaVH.P-VpNWIKaARFEEc`); those are
  consensus characters, not residue rows.

## Sources

- [HMMER User Guide](http://eddylab.org/software/hmmer/Userguide.pdf): the
  Stockholm alignment format and HMMER's annotation conventions.
- [Biopython `Bio.AlignIO.StockholmIO` documentation](https://biopython.org/docs/latest/api/Bio.AlignIO.StockholmIO.html)
  and [`Bio.Align.stockholm`](https://biopython.org/docs/latest/api/Bio.Align.stockholm.html):
  parser and writer behaviour, including `#=GF`, `#=GS`, `#=GR` and `#=GC`
  lines.
- [EMBOSS Sequence Formats, Stockholm](https://emboss.sourceforge.net/docs/themes/SequenceFormats.html):
  the Stockholm (Pfam) format entry.
- [Stockholm format, Wikipedia](https://en.wikipedia.org/wiki/Stockholm_format):
  a summary of the record types and the `//` terminator.
