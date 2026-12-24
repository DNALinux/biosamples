# PHRED PHD

PHD ('phd' format) stores per-base nucleotide calls with their Phred quality, peak
index and trace information — output of the Phred base caller (Ewing & Green, 1998) and
input for phrap/consed assemblies. The variants here include 454- and Solexa-derived
calls.

**Files here (5):**

```text
README.md                                                         6.7 KB
phd1.phd                                                         28.7 KB
phd2                                                              1.9 KB
phd_454                                                           0.5 KB
phd_solexa                                                        0.7 KB
```

**Where they come from:** `phd1` (the sample seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples)), `phd2`, `phd_454`, `phd_solexa` from [Biopython Tests/Phd](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file; the format is described in the Phred documentation.

## The format, records and three columns

A PHD file is made of records that start with `BEGIN_SEQUENCE`, end with
`END_SEQUENCE`, and contain a comment block and a `BEGIN_DNA` block. One file
can hold several records: `phd1.phd` has three and `phd_solexa` has two,
while `phd2` and `phd_454` have one each. A record from `phd2` starts:

```text
BEGIN_SEQUENCE ML4924R

BEGIN_COMMENT

CHROMAT_FILE: ML4924R
ABI_THUMBPRINT: 0
PHRED_VERSION: 0.980904.e
CALL_METHOD: phred
QUALITY_LEVELS: 99
TIME: Thu Jun 21 11:27:03 2001
TRACE_ARRAY_MIN_INDEX: 0
TRACE_ARRAY_MAX_INDEX: 8792
CHEM: term
DYE: big

END_COMMENT

BEGIN_DNA
a 6 1
c 6 20
t 6 17
t 8 26
t 8 35
g 12 48
```

`BEGIN_SEQUENCE` is followed by the record name on the same line.
`BEGIN_COMMENT` ... `END_COMMENT` holds `key: value` lines, with optional
blank lines between them. The keys seen in this folder are `CHROMAT_FILE`,
`ABI_THUMBPRINT`, `PHRED_VERSION`, `CALL_METHOD`, `QUALITY_LEVELS`, `TIME`,
`TRACE_ARRAY_MIN_INDEX`, `TRACE_ARRAY_MAX_INDEX`, `TRIM`,
`TRACE_PEAK_AREA_RATIO`, `CHEM` and `DYE`; Biopython's `Bio.Sequencing.Phd`
module recognises this same list. Not every file has all keys. `phd1.phd`,
`phd2` and `phd_454` have `QUALITY_LEVELS: 99`; `phd_solexa` has only `TIME`
and `CHEM: solexa`, which matches the Consed README's statement that the
only required fields in a PHD ball comment are `TIME` and `CHEM`. `phd1.phd`
also has `TRIM: 3 391 0.0500` in its first record and `TRIM: -1 -1 0.0500`
in its third, and `TRACE_PEAK_AREA_RATIO: 0.1467` in its first.

`BEGIN_DNA` ... `END_DNA` holds one base per line. In `phd1.phd`, `phd2` and
`phd_454` each line has three fields: base, quality and peak position. The
base column is lowercase `a c g t` or `n`; the quality column is an integer
score; the peak position is an index into the trace array. Examples from
`phd2` include `a 6 1`, `c 6 20`, `t 8 26` and `n 4 297`; the peak positions
in `phd2` run from 1 to 1958, inside `TRACE_ARRAY_MAX_INDEX: 8792`. In
`phd1.phd`, qualities run from 0 to 68 and peak positions stay within the
declared trace range (for example, peak index 6 to 10864 with
`TRACE_ARRAY_MAX_INDEX: 10867` in the first record).

The third field is optional. In `phd_solexa` each DNA line has only two
fields, base and quality:

```text
# solexa file ../solexa_dir/solexa_reads.fastq (beginning)

BEGIN_SEQUENCE HWI-EAS94_4_1_1_537_446 1
BEGIN_COMMENT
TIME: Wed Dec 24 11:21:50 2008
CHEM: solexa
END_COMMENT
BEGIN_DNA
g 30
c 30
c 30
a 30
```

The Consed README calls a concatenation of PHD records with a leading `#`
comment, a version number at the end of `BEGIN_SEQUENCE` and optional peak
positions a "phd ball"; its examples are the same Solexa and 454 files
shipped here. `phd_454` has `CHEM: 454`, `CHROMAT_FILE:
sff:reads.sff:EBE03TV04IHLTF`, 30 bases with qualities 22 to 37, and peak
positions 91 to 4689 inside `TRACE_ARRAY_MAX_INDEX: 4723`. `phd_solexa` has
40 bases per record with qualities from 5 to 30 and no peak column.

Biopython's `Bio.SeqIO` PHD parser stores the quality column as
`phred_quality` for every PHD record, including the `phd_454` and `phd_solexa`
files; their comments give `CHEM: 454` and `CHEM: solexa`, but the file
itself carries no separate score-scale definition.

### Things a reader must cope with

- **Two- and three-column DNA rows.** `phd_solexa` omits peak positions;
  a parser must accept lines with either two or three whitespace-separated
  fields. Biopython's parser does (`len(parts) in [2, 3]`).
- **Extra token after the record name.** Consed's phd ball format puts a
  version number at the end of `BEGIN_SEQUENCE`, as in
  `BEGIN_SEQUENCE HWI-EAS94_4_1_1_537_446 1` and
  `BEGIN_SEQUENCE EBE03TV04IHLTF.77-243 1`. Biopython takes everything after
  `BEGIN_SEQUENCE ` as the record name, so the trailing ` 1` becomes part of
  the name; a reader that splits the line into a name and a separate version
  field will disagree with Biopython.
- **Several records in one file.** `phd1.phd` has three records and
  `phd_solexa` has two. Biopython's `Bio.Sequencing.Phd.read` raises
  `ValueError` if a file has more than one record, while `parse` iterates.
  `SeqIO.parse(..., "phd")` also yields one record at a time.
- **Leading `#` comment and blank lines.** `phd_solexa` begins with
  `# solexa file ...` before the first `BEGIN_SEQUENCE`, and blank lines
  separate records. A parser should skip lines before the first
  `BEGIN_SEQUENCE` and blank lines inside comment blocks.
- **Comments vary by source.** ABI files carry `CHROMAT_FILE`,
  `ABI_THUMBPRINT`, `PHRED_VERSION`, `CALL_METHOD`, `DYE` and `TRIM`; the
  454 and Solexa files carry only a subset, and `CHROMAT_FILE` can be a
  pseudo-path such as `sff:reads.sff:EBE03TV04IHLTF`, not an openable file
  path on disk.
- **Base letters include `n`.** `phd2` has `n 4 297`; `phd1.phd`'s third
  record has 16 `n` bases. Qualities can be 0 (the third record of `phd1.phd`
  has minimum 0 and maximum 19), so do not treat zero as a missing field.
- **File naming is not fixed.** Only `phd1.phd` carries the `.phd` extension;
  `phd2`, `phd_454` and `phd_solexa` have no extension even though they are
  PHD data.

## Sources

- [Consed 29.0 README](http://www.phrap.org/consed/distributions/README.29.0.txt),
  section 27 "SAMPLE PHD BALL FORMAT": the `BEGIN_SEQUENCE` version token,
  optional peak positions, leading `#` comment, required `TIME` and `CHEM`
  fields, and the Solexa and 454 examples.
- [Phred, Phrap and Consed documentation](http://www.phrap.org/phredphrap/phred.html):
  the PHRED base caller and its file formats.
- [Biopython `Bio.SeqIO.PhdIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.PhdIO.html)
  and [`Bio.Sequencing.Phd`](https://biopython.org/docs/latest/api/Bio.Sequencing.Phd.html):
  the comment keywords, two- or three-column DNA rows, and parsing of multiple
  records.
