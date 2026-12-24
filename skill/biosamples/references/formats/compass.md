# COMPASS

COMPASS (Sadreyev & Grishin, 2003) compares profile-hidden-Markov models; this
folder holds its output profile comparisons used by Biopython's parser.

**Files here (3):**

```text
README.md                                                         6.3 KB
comtest1                                                          1.8 KB
comtest2                                                          1.5 KB
```

**Where they come from:** `comtest1`, `comtest2` from [Biopython Tests/Compass](https://github.com/biopython/biopython/tree/master/Tests/Compass).

**Reference files:** Format reference: COMPASS documentation (Duke bioinformatics).

## The format, block by block

A COMPASS comparison starts with six header lines and then a set of 3-line
alignment groups. `comtest1` is a self-comparison of the same alignment file.
Its first line begins with four literal dots before `Ali1`:

```text
....Ali1: 60456.blo.gz.aln      Ali2: 60456.blo.gz.aln
Threshold of effective gap content in columns: 0.5
length1=388     filtered_length1=386    length2=388     filtered_length2=386
Nseqs1=399      Neff1=12.972    Nseqs2=399      Neff2=12.972
Smith-Waterman score = 2759      Evalue = 0.00e+00

QUERY   2      LSDRLELVSASEIRKLFDIAAGMKDVISLGIGEPDFDTPQHIKEYAKEALDKGLTHYGPN
               ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
QUERY   2      LSDRLELVSASEIRKLFDIAAGMKDVISLGIGEPDFDTPQHIKEYAKEALDKGLTHYGPN
```

The header gives the two alignment files (`Ali1`, `Ali2`), the effective gap
threshold, raw and filtered lengths for each profile, sequence counts and
effective sequence counts (`Neff`), and the Smith-Waterman score with its
E-value. The alignment rows are labelled `QUERY` for both sides. The first row
has `QUERY`, a right-aligned start position, and the aligned segment; the second
line is the match line, starting with 15 spaces and using `+` for similar
positions and spaces for mismatches; the third line is the second aligned
segment with its own position. Each line holds up to 60 alignment columns:
`QUERY` and 15 characters of prefix make a 75-character full-width line.

`comtest1` has seven row pairs in total; the first pair starts at position 2,
and later pairs show a blank position field:

```text
QUERY          IGLLELREAIAEKLKKQNGIEADPKTEIMVLLGANQAFLMGLSAFLKDGEEVLIPTPAFV
               ++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
QUERY          IGLLELREAIAEKLKKQNGIEADPKTEIMVLLGANQAFLMGLSAFLKDGEEVLIPTPAFV
```

`comtest2` contains four separate comparison blocks. Each block repeats the full
six-line header and compares `60456.blo.gz.aln` with a different `allscop//`
profile:

```text
Ali1: 60456.blo.gz.aln  Ali2: allscop//14982.blo.gz.aln
Threshold of effective gap content in columns: 0.5
length1=388     filtered_length1=386    length2=116     filtered_length2=115
Nseqs1=399      Neff1=12.972    Nseqs2=1        Neff2=11.313
Smith-Waterman score = 35        Evalue = 1.01e+03

QUERY   178    KKDLEEIAD
               ++ ++++++
QUERY   9      QAAVQAVTA
```

The four second-profile names are `allscop//14982.blo.gz.aln`,
`allscop//14983.blo.gz.aln`, `allscop//14984.blo.gz.aln` and
`allscop//15010.blo.gz.aln`. Their scores are 35, 35, 37 and 37, with E-values
`1.01e+03`, `1.01e+03`, `5.75e+02` and `5.75e+02`. The third block shows
characters beyond plain amino-acid letters:

```text
QUERY   371    LEEAMDRMER~~~V
               + ++++ + +   +
QUERY   76     LQNFIDQLDNpddL
```

Here `~` characters appear in the first row and the lowercase `pdd` appears at the
end of the second row. The last block is only six columns wide:

```text
QUERY   163    LIINSP
               ++++++
QUERY   32     LFDAHD
```

### Things a reader must cope with

- **`comtest1` starts with four dots.** The first line is
  `....Ali1: 60456.blo.gz.aln      Ali2: 60456.blo.gz.aln`, while `comtest2`
  starts directly with `Ali1:`. A parser looking for a line that starts exactly
  with `Ali1:` will miss `comtest1`; allow leading dots or search for `Ali1:`
  inside the line.
- **A file can contain several comparisons.** `comtest2` has four complete
  comparison blocks, each starting again at `Ali1:` with its own lengths,
  scores and E-values. `comtest1` has one block with seven 3-line alignment
  groups. Detect blocks on the `Ali1:` line, not on line numbers.
- **Both aligned rows are named `QUERY`.** There are no per-sequence names such
  as the original profile IDs inside the alignment area. The first row belongs
  to `Ali1` and the third line to `Ali2` by position in the block.
- **Position numbers can be blank.** The first group of `comtest1` shows
  `QUERY   2` on both rows, but the later groups show `QUERY` followed by
  blanks where the position field would be. In `comtest2` every group shows a
  position on both rows (`178` and `9`, `371` and `76`, `163` and `32`). Treat
  the position as optional and keep the 15-character sequence prefix fixed.
- **Alignment characters include gaps, lowercase letters and spaces.** The match
  line can contain spaces between `+` signs, and `comtest2` has `~` gap
  characters in a sequence row and lowercase `pdd` in another. Do not assume
  the aligned strings contain only uppercase amino acids.
- **Filtered lengths differ from raw lengths.** In `comtest2` the first block
  has `length2=116` but `filtered_length2=115`; columns with high gap content
  are removed before comparison. Read both values; they are not duplicates.
- **E-values use scientific notation.** Values appear as `0.00e+00`, `1.01e+03`
  and `5.75e+02`, with two-digit exponents and a sign after `e`. Parse them as
  floats rather than integers.
- **Line widths vary.** Full groups are 75 characters, but short blocks are 24
  characters (the 9-residue `comtest2` block), 29 characters (the 12-residue
  block), 21 characters (the 6-residue block), and `comtest1`'s last group is
  41 characters. Blank lines separate groups and blocks, and
  files end with blank lines.

## Sources

- [COMPASS paper (Sadreyev & Grishin, 2003), J Mol Biol](https://pubmed.ncbi.nlm.nih.gov/12547212/):
  the method for comparing multiple protein alignments and assessing statistical
  significance.
- [COMPASS server paper (Sadreyev et al., 2007), Nucleic Acids Res](https://pubmed.ncbi.nlm.nih.gov/17517780/):
  the remote homology inference server built on COMPASS.
- [Biopython Tests/Compass](https://github.com/biopython/biopython/tree/master/Tests/Compass):
  the directory containing `comtest1` and `comtest2`.
