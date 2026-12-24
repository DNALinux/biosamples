# EMBOSS reports

EMBOSS (Rice, Longden & Bleasby, 2000) outputs pairwise alignments from `needle`
(Needleman–Wunsch) and `water` (Smith–Waterman) and local similarity tools in a
human-readable pairwise report style, also produced by `matcher`. Parsed by
Biopython/BioPerl AlignIO.

**Files here (4):**

```text
README.md                                                         7.1 KB
matcher_pair.txt                                                  3.1 KB
needle.txt                                                        5.0 KB
water.txt                                                         1.2 KB
```

**Where they come from:** `needle.txt`, `water.txt`, `matcher_pair.txt` from [Biopython Tests/Emboss](https://github.com/biopython/biopython/tree/master/Tests/Emboss).

**Reference files:** Format reference: the [EMBOSS user manual](https://emboss.sourceforge.net/).

## The format, block by block

An EMBOSS pairwise report starts with a comment banner beginning with `#`.
`needle.txt` gives the fullest header:

```text
########################################
# Program: needle
# Rundate: Sun 27 Apr 2007 17:20:35
# Commandline: needle
#    [-asequence] Spo0F.faa
#    [-bsequence] paired_r.faa
#    -sformat2 pearson
# Align_format: srspair
# Report_file: ref_rec .needle
########################################
```

`matcher_pair.txt` uses the same banner with `-aformat pair` and
`-alternatives 5`; `water.txt` (dated 2002) has no `Commandline` lines and
reports `# Report_file: stdout`. Each alignment is then delimited by
`#=======================================` lines. Its header block names the two
sequences, matrix, gap penalties and statistics:

```text
#=======================================
#
# Aligned_sequences: 2
# 1: ref_rec
# 2: gi|94968718|receiver
# Matrix: EBLOSUM62
# Gap_penalty: 10.0
# Extend_penalty: 0.5
#
# Length: 124
# Identity:      32/124 (25.8%)
# Similarity:    64/124 (51.6%)
# Gaps:          17/124 (13.7%)
# Score: 112.0
#
#
#=======================================

ref_rec            1 KILIVDD----QYGIRILLNEVFNKEGYQTFQAANGLQALDIVTKERPDL     46
                      :|:.||    :.|.|::|.:  :.|.....:|.:|.||:.:..:..|.:
gi|94968718|r      1 -VLLADDHALVRRGFRLMLED--DPEIEIVAEAGDGAQAVKLAGELHPRV     47
```

The alignment rows have a fixed layout. The sequence name occupies the first
13 columns (long names are truncated: `gi|94968718|receiver` appears as
`gi|94968718|r`), the starting residue number is right-aligned in columns 14 to
20 (ending at index 19 in zero-based terms), a space separates it from the
residues, and 50 residues start at column 22. The ending residue number is
right-aligned at the end of the 78-character row. The match line has 21 leading
spaces and 50 match characters aligned under the residues: `|` for identities,
`:` and `.` for similarity levels, and spaces for mismatches. Gaps in either
sequence are shown as `-`. Rows wrap after 50 alignment columns:

```text
ref_rec           47 VLLDMKIPGMDGIEILKRMKVIDENIRVIIMTAYGELDMIQESKELGALT     96
                     |::|..:|||.|::..|:::....:|.|:::|.:.|...::.:.|.||..
gi|94968718|r     48 VVMDCAMPGMSGMDATKQIRTQWPDIAVLMLTMHSEDTWVRLALEAGANG     97
```

The three files differ in what they contain:

- `needle.txt` has five alignment blocks, each pairing `ref_rec` with one
  receiver sequence from `paired_r.faa`. Scores range from `112.0` to `156.5`;
  the first block is 25.8% identical with 17 gaps.
- `water.txt` has one alignment block for `IXI_234` and `IXI_235`: length 131,
  identity 112/131 (85.5%), similarity 112/131 (85.5%), 19 gaps and score
  `591.5`. It is a local alignment and its rows start at residue 1 of both
  sequences.
- `matcher_pair.txt` has five alignment blocks for `HBA_HUMAN` and `HBB_HUMAN`,
  from `-alternatives 5`. The first is the long 145-column alignment (63/145
  identical, score 264); the others are short local matches of 10 to 18 columns
  (scores 32, 28, 23 and 23). The gap penalties here are `14` and `4`, and
  scores are printed as integers rather than decimals.

A file ends with two `#---------------------------------------` divider lines.

### Things a reader must cope with

- **One file can contain several alignments.** `needle.txt` and
  `matcher_pair.txt` each contain five blocks delimited by pairs of
  `#=======================================` lines; `water.txt` contains one. Read
  blocks until the `#---------------------------------------` footer and do not
  assume a single alignment per file.
- **Row labels are truncated but header names are complete.** The header gives
  `# 2: gi|94968718|receiver`, while the alignment rows show
  `gi|94968718|r`. Match the two rows to sequences by their order in the block,
  or match the first 13 characters of the header name; exact string equality
  fails on long names.
- **Coordinates do not always start at 1.** In `matcher_pair.txt` the first
  block begins at `HBA_HUMAN` residue 3 and `HBB_HUMAN` residue 4; the short
  blocks start at 61 and 132, 91 and 18, 81 and 69, 11 and 127. The rows carry
  their own start and end numbers, so track offsets instead of assuming the
  first aligned residue is position 1.
- **Residue rows and match rows look alike.** Residue rows have a name, a start
  number, sequence and an end number; match rows have only 21 spaces and
  symbols. The match line can begin with a space (a mismatch in the first
  column), and gap columns contain `-` in only one of the two sequence rows.
  Parse alignment columns positionally; splitting on whitespace loses gaps and
  column alignment.
- **Header syntax varies by program and version.** `water.txt` has no
  `Commandline` lines, uses `# Program:  water` with two spaces, and has fewer
  comment lines. `needle.txt` and `matcher_pair.txt` include a `Commandline`
  block whose continuation lines start with `#    `. `needle.txt` also has a
  `Report_file` value containing a space (`ref_rec .needle`).
- **Scores and gap penalties change type.** `needle` and `water` print decimal
  scores (`112.0`, `591.5`) and decimal penalties (`10.0`, `0.5`), while
  `matcher` prints integer scores (`264`) and integer penalties (`14`, `4`).
  Treat the values as numeric text, not as fixed-width integers or floats.
- **Global versus local alignments.** `needle` is global and its rows span the
  sequences including terminal gaps; `water` is local; `matcher` reports
  alternative local matches. Do not interpret a short block from
  `matcher_pair.txt` as a full-length alignment of the two proteins.

## Sources

- [EMBOSS](https://emboss.sourceforge.net/): the EMBOSS project and manual.
- [EMBOSS alignment formats](https://emboss.sourceforge.net/docs/themes/AlignFormats.html):
  documentation of the `pair` and `srspair` report formats.
- [EMBOSS needle documentation](https://emboss.sourceforge.net/apps/release/6.6/emboss/apps/needle.html):
  the global alignment program that produced `needle.txt`.
- [EMBOSS water documentation](https://emboss.sourceforge.net/apps/release/6.6/emboss/apps/water.html):
  the local alignment program that produced `water.txt`.
- [Biopython Tests/Emboss](https://github.com/biopython/biopython/tree/master/Tests/Emboss):
  the directory containing these EMBOSS reports.
