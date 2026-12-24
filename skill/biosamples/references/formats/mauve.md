# Mauve XMFA

Extensible Multi-FASTA (XMFA) is the output of progressiveMauve (Darling et al.,
2004): locally-collinear blocks (LCBs) of one or more genomes, each with coordinates and
gap-filled sequence — the standard whole-genome rearrangement alignment format. Consumed
by Mauve's viewers, Mugsy and Biopython's experimental readers.

**Files here (4):**

```text
README.md                                                         7.2 KB
combined.xmfa                                                     0.6 KB
simple.xmfa                                                      28.2 KB
simple.xmfa.backbone                                              0.2 KB
```

**Where they come from:** `simple.xmfa`, `combined.xmfa`, `simple.xmfa.backbone` from [Biopython Tests/Mauve](https://github.com/biopython/biopython/tree/master/Tests/Mauve).

**Reference files:** `simple.xmfa.backbone` is the companion backbone (the LCB summary) of the same alignment. Format: Mauve manual.

## The format, blocks and backbone

An XMFA file begins with `#FormatVersion Mauve1`, followed by metadata lines
for each input sequence (`#Sequence1File combined.fa`, `#Sequence1Entry 1`,
`#Sequence1Format FastA`, and likewise for `Sequence2`, `Sequence3`, ...)
and a `#BackboneFile ...` line. Fields after the `#` key are tab-separated on
disk. `simple.xmfa` lists two sequences in `unknown.fa`; `combined.xmfa`
lists three sequences in `combined.fa`.

The alignment is a series of blocks separated, and ended, by a line
containing `=`. Each block starts with one or more FASTA-like headers of the
form

```text
> seq_num:start-end strand comments
```

followed by sequence rows. The `combined.xmfa` first block is short enough to
show whole:

```text
> 1:2-49 - combined.fa
AAGCCCTCCTAGCACACACCCGGAGTGG-CCGGGCCGTACTTTCCTTTT
> 2:0-0 + combined.fa
-------------------------------------------------
> 3:2-48 + combined.fa
AAGCCCTGC--GCGCTCAGCCGGAGTGTCCCGGGCCCTGCTTTCCTTTT
=
```

Here `seq_num` is the 1-based sequence number matching `#SequenceN...`;
`start-end` is the range in that genome; `-` or `+` is the strand; and the
rest of the header is source text or a comment. `simple.xmfa` appends a
trailing comment `# 1` or `# 2` to its headers:

```text
> 1:1-5670 + unknown.fa # 1
ATATTAGGTTTTTACCTACCCAGGAAAAGCCAACCAACCTCGATCTCTTGTAGATCTGTTCTCTAAACGAACTTTAAAAT
CTGTGTAGCTGTCGCTCGGCTGCATGCCTAGTGCACCTACGCAGTATAAACAATAATAAATTTTACTGTCGTTGACAAGA
```

`start-end` counts ungapped bases of the genome, while every sequence row in
a block is padded with `-` to the same number of alignment columns. In
`simple.xmfa` the second block is 4420 columns long, but its headers say
`1:5671-9940 -` and `2:7141-11410 +`, each spanning 4270 bases; each row
contains 150 `-` characters. In `combined.xmfa`, `1:2-49 -` spans 48 bases
and is written as 49 columns with one gap, while `3:2-48 +` spans 47 bases
and is written as 49 columns with two gaps. The `2:0-0 + combined.fa` row is
all dashes: `0-0` means that sequence contributes no bases to that block,
though the row is still present to keep the columns aligned. The Mauve user
guide says the first LCB lists all input genomes, using `0-0` for those that
did not align there.

The two XMFA files show different block structures and line wrapping:

- `simple.xmfa` has 2 sequences (14910 and 12880 bases) and 5 blocks. The
  first block has both sequences on the forward strand from base 1 to 5670.
  Blocks 3, 4 and 5 contain only one sequence each (4970, 1470 and 1470
  columns). Sequence rows are wrapped at 80 characters, with a shorter last
  line.
- `combined.xmfa` has 3 sequences (50, 41 and 49 bases; the header names
  `combined.fa`) and 6 blocks. Its first block holds all three sequences,
  including the `0-0` all-gap row; the remaining five blocks are singleton
  blocks of 1, 1, 41, 1 and 1 columns. Sequence rows are not wrapped and are
  49 characters long in the first block. The Mauve user guide notes that the
  Mauve GUI requires every input nucleotide to be recorded exactly once, so
  unaligned segments appear as ungapped singleton entries.

`simple.xmfa.backbone` is a tab-separated file whose header names two
coordinate pairs per row:

```text
seq0_leftend	seq0_rightend	seq1_leftend	seq1_rightend
1	5670	1	5670
-6891	-9940	7141	10190
-5671	-6740	10341	11410
6741	6890	0	0
0	0	5671	7140
0	0	10191	10340
```

The fields are tab-separated. The Mauve manual
describes the progressiveMauve backbone format as recording segments that
are conserved among genomes, with left and right coordinates for each
genome, negative coordinates for inverted orientation, and zeros when a
genome lacks homology to that segment. The six rows here are backbone
segments, not one row per XMFA block: the 4420-column second block of
`simple.xmfa` is represented across rows 2, 3, 4 and 6, while some singleton
blocks are absent from the backbone file.

### Things a reader must cope with

- **Headers are FASTA-like but not plain FASTA.** A block header starts with
  `>` and holds a sequence number, coordinates, a strand character and free
  comment text. `simple.xmfa` has a trailing `# 1` style comment, and
  `combined.xmfa` has none; parse tokens rather than assuming the line ends
  after the filename.
- **Coordinates and columns are different counts.** `start-end` is the span
  of bases in the genome; the sequence row is the gapped alignment and can be
  longer. In `simple.xmfa` block 2, a 4270-base span occupies 4420 columns due
  to 150 gaps.
- **`0-0` with all dashes is a valid row.** It is not a missing line and not
  a parse error; the column count stays equal to the other rows in the block.
- **Strand and coordinate order.** In these files minus-strand headers still
  give the coordinates in ascending order, as in `1:2-49 -` and
  `1:5671-9940 -`, with the strand carried in its own field.
- **Wrapping varies.** `simple.xmfa` wraps rows at 80 characters and has
  short final lines; `combined.xmfa` puts each row on one 49-character line.
  Concatenate lines until the next `>` or `=`.
- **`=` ends a block, including the last one.** Both files end with a line
  containing `=`; do not drop the final block because no following header
  appears.
- **The backbone is not the XMFA.** `simple.xmfa.backbone` has six rows while
  `simple.xmfa` has five blocks, and the `#BackboneFile` header names
  `simple.xmfa.bbcols` and `combined.xmfa.bbcols`, which are not in this
  folder. Use the XMFA blocks for the alignment and the `.backbone` file for
  the conserved-segment summary.

## Sources

- [Mauve User Guide, File Formats](https://darlinglab.org/mauve/user-guide/files.html):
  the XMFA header structure, `=`-separated sub-alignments, Mauve GUI `0-0`
  and singleton-entry conventions, and the progressiveMauve backbone format
  with negative coordinates and zeros.
- [Mauve project page](https://darlinglab.org/mauve/mauve.html): overview of
  the progressiveMauve aligner.
- [Darling et al. (2004), Mauve: multiple alignment of conserved genomic
  sequence with rearrangements, PMC442156](https://pmc.ncbi.nlm.nih.gov/articles/PMC442156/):
  the original Mauve paper.
- [Biopython `Bio.AlignIO.MauveIO` documentation](https://biopython.org/docs/latest/api/Bio.AlignIO.MauveIO.html)
  and [`Bio.Align.mauve`](https://biopython.org/docs/latest/api/Bio.Align.mauve.html):
  XMFA parsing examples and the treatment of `0-0` entries.
