# Consed ACE

ACE is the assembly file format written by phrap and read by the Consed
auto-finishing editor (Gordon et al. 1998): contigs ('CO' records), their reads ('AF'),
and sequence/quality per read. Also produced by MIRA, SGA and Newbler export tools.

**Files here (4):**

```text
README.md                                                         8.4 KB
consed_sample.ace                                                14.7 KB
contig1.ace                                                      41.3 KB
seq.cap.ace                                                      10.5 KB
```

**Where they come from:** `contig1.ace` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); `consed_sample.ace`, `seq.cap.ace` (CAP3-style) from [Biopython Tests/Ace](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file; format described in the Consed README (Gordon lab).

## The format, contigs and reads

ACE is line-oriented text. The first line gives the number of contigs and the
total number of reads, as in the top of `contig1.ace`:

```text
AS 2 16

CO Contig1 856 2 31 U
aatacgGGATTGCCCTAGTAACGGCGAGTGAAGCGGCAACAGCTCAAATT
TGAAATCTGGCCCCCCGGCCCGAGTTGTAATTTGTAGAGG*ATGCTTCTG
```

The Consed README defines these fields as:

- `AS <number of contigs> <total number of reads in file>`.
- `CO <contig name> <# of bases> <# of reads in contig> <# of base segments> <U or C>`.
  The final `U` or `C` says whether the contig was complemented from the way
  phrap created it; it is always `U` for phrap ACE files. The number of base
  segments is the number of `BS` lines (31 in this Contig1, 214 in Contig2,
  156 in `consed_sample.ace`, and 0 in `seq.cap.ace`).

The contig sequence follows the `CO` line. It includes pad characters `*`
inserted so that some read with an extra base has room at that position; a
position counting `*` is a padded position, one that does not is an unpadded
position. The sequence is followed by a blank line and a `BQ` line. `BQ`
starts the quality values for the unpadded consensus bases, so qualities are
given for the base characters but not for `*`. The counts reflect that:
`consed_sample.ace` has 1475 consensus characters including 7 `*`, and 1468
`BQ` values; `contig1.ace` Contig1 has 856 characters including one `*` and
855 values; `seq.cap.ace` has 1222 characters including 7 `*` and 1215
values.

In `consed_sample.ace` and `contig1.ace`, the consensus letter case matches
the `BQ` score: lowercase letters occur at `BQ` values 0 to 19 and uppercase
letters at 20 or higher (observed ranges are 0 to 19 and 20 to 90 in
`consed_sample.ace`, 0 to 19 and 20 to 90 in `contig1.ace`). `seq.cap.ace`
is all uppercase even though its `BQ` values include values as low as 3.

After `BQ` come the read placement and base-segment records. In
`contig1.ace`:

```text
AF BL060c3-LR5.g.ab1 C -14
AF BL060c3-LR0R.b.ab1 U 1
BS 1 10 BL060c3-LR0R.b.ab1
BS 11 49 BL060c3-LR5.g.ab1
```

`AF <read name> <C or U> <padded start consensus position>` gives the
read's placement in the contig. `C` or `U` means complemented or
uncomplemented, and the start position is 1-based and counts consensus `*`
characters. The start can be negative, as in `BL060c3-LR5.g.ab1` (`-14`).
`BS <padded start> <padded end> <read name>` says which read phrap chose as
the consensus over that range. `BS` lines are optional: the Consed README
notes they do not make much sense for assemblers other than phrap, and
`seq.cap.ace` has none (its `CO` line says 0 base segments).

Reads are written after the `AF` and `BS` records, in blocks beginning with
`RD`. The start of an `RD` block in `contig1.ace`:

```text
RD BL060c3-LR5.g.ab1 868 0 0
tagcgaggaaagaacccaacaGgaTTGCCCTAGTAACGGCGAGTGAAGCG
```

The `RD` line is `RD <read name> <# of padded bases> <# of whole read info
items> <# of read tags>`; the last two fields are `0 0` in every read in
this folder. The read sequence includes `*` and is written in the orientation
phrap used to align it against the consensus, so it may be complemented
relative to the sequencing trace. The declared length equals the length of
the concatenated sequence rows for every read in these files (for example,
868 for `BL060c3-LR5.g.ab1`).

After a blank line comes the quality-clipping record, for example
`QA 80 853 22 856`. The four integers are `<qual clipping start> <qual
clipping end> <align clipping start> <align clipping end>`. They are 1-based
offsets from the left end of the read as displayed and count `*` characters;
for bottom-strand reads they are offsets from the other end. The Consed
README allows `-1 -1` for low-quality or unaligned reads; all values in these
three files are positive. An optional `DS` line may follow with read
metadata (`CHROMAT_FILE`, `PHD_FILE`, `TIME`, `CHEM`, `DYE`, `TEMPLATE`,
`DIRECTION`). In `consed_sample.ace`, a `DS` line is:

```text
DS CHROMAT_FILE: K26-217c PHD_FILE: K26-217c.phd.1 TIME: Thu Sep 12 15:42:38 1996
```

`contig1.ace` has `DS` lines with `CHEM: term DYE: big TIME: ...` for its
second contig's reads, while `seq.cap.ace` has empty `DS ` lines and some
reads have no `DS` line at all.

Other brace-delimited records can be interspersed between reads and after
contigs. `RT{...}` holds transient read tags, `CT{...}` holds consensus tags
(including comments and oligo tags), and `WA{...}` and `WR{...}` also appear
in these files. A comment tag from `consed_sample.ace`:

```text
CT{
Contig1 comment consed 996 1007 971218:180623
This is line 1 of a comment
There may be any number of lines
}
```

Biopython's ACE parser notes that `WA`, `CT`, `RT` and `WR` tags from the
end of a file can appear anywhere and may refer to an earlier contig or
read; it treats them as footer metadata during parsing.

`contig1.ace` holds two contigs (`AS 2 16`): Contig1 has 856 bases, 2 reads
and 31 `BS` lines, and Contig2 has 3296 bases, 14 reads and 214 `BS` lines.
`consed_sample.ace` has one contig of 1475 bases, 8 reads and 156 `BS` lines.
`seq.cap.ace` has one contig of 1222 bases, 6 reads and 0 `BS` lines; its
reads are named `R1` to `R6`, its `DS` lines are empty, and its read and
consensus rows contain `*` and runs of `N`.

### Things a reader must cope with

- **`*` is a pad, not a base.** It appears in consensus and read sequences,
  has no `BQ` quality value, and counts as a padded position in `AF`, `BS`,
  `RD` and `QA` coordinates. A reader that strips `*` will shift every later
  coordinate.
- **`BQ` is shorter than the consensus.** When `*` characters are removed,
  `BQ` has one value per remaining base; use the `*` positions, not just the
  line length, to align qualities to the consensus.
- **Case is not a universal quality signal.** In the phrap files it matches
  the `BQ` threshold of 20, but `seq.cap.ace` is all uppercase despite low
  `BQ` values. Do not infer quality from case in a CAP3-style file.
- **`BS` lines are optional.** `seq.cap.ace` has none and its `CO` field is
  0; the blank line after `AF` leads directly to the read blocks instead.
- **`RD` and `QA` wrapping varies.** The phrap files wrap at 50 columns and
  `seq.cap.ace` at 60, but `seq.cap.ace` has shorter first lines (for
  example `RD R1` begins with an 11-character line). Concatenate lines until
  the blank line before `QA`.
- **`DS` is optional and may be empty.** Some reads have no `DS` line, and
  `seq.cap.ace` has lines that are just `DS `.
- **Brace records are not sequence data.** `RT{`, `CT{`, `WA{` and `WR{`
  blocks can appear between reads and after the last contig; their contents
  include free-text comments and tags referring to earlier records. Parse
  them by their closing `}` line rather than treating them as read data.
- **Multiple contigs in one file.** `contig1.ace` has two `CO` records;
  `AS` gives the total count. Reset state at each `CO` line.

## Sources

- [Consed home page](http://www.phrap.org/consed/consed.html) and the
  [Consed 29.0 README](http://www.phrap.org/consed/distributions/README.29.0.txt),
  section 26 "ACE FILE FORMAT": the `AS`, `CO`, `AF`, `BS`, `RD`, `QA`, `DS`,
  `RT{` and `CT{` record definitions and the `*` pad convention.
- [Biopython `Bio.SeqIO.AceIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.AceIO.html)
  and [`Bio.Sequencing.Ace`](https://biopython.org/docs/latest/api/Bio.Sequencing.Ace.html):
  parser classes, quality handling and footer-tag notes.
- Gordon et al. (1998), Consed: a graphical tool for sequence finishing
  (Genome Research 8:195), cited on the Consed page: the original Consed
  paper.
