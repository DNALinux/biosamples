# Clustal alignment

The Clustal format — consensus/identity line below each block of each alignment
('CLUSTAL W' header, ':'/'.'/' ' identity marks) — was born with the original Clustal
(Higgins & Sharp 1988) and has been the human-readable MSA output of ClustalW/Omega,
MUSCLE, MAFFT, ProbCons and kalign ever since. Parsed by Bio.AlignIO, bioperl, and
virtually every MSA tool.

**Files here (8):**

```text
README.md                                                         6.8 KB
clustalw.aln                                                      3.3 KB
example.aln                                                      19.8 KB
muscle.aln                                                        3.8 KB
opuntia.aln                                                       2.4 KB
probcons.aln                                                      0.8 KB
promals3d.aln                                                    11.6 KB
protein.aln                                                      15.3 KB
```

**Where they come from:** `example.aln`, `conglycinin…fasta`-derived seeds from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); numerous aligner outputs (`clustalw`, `muscle`, `probcons`, `protein`, `promals3d` files) from [Biopython Tests/Clustalw](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file; format documented in the Clustal/Omega manual.

## The format, block by block

A Clustal file starts with a title line and then writes the alignment in
blocks. `clustalw.aln` starts with `CLUSTAL W (1.81) multiple sequence
alignment`. Other writers put their own text there: `MUSCLE (3.8) multiple
sequence alignment` in `muscle.aln`, `PROBCONS version 1.12 multiple sequence
alignment` in `probcons.aln`, and `CLUSTAL format multiple sequence alignment
by PROMALS3D` in `promals3d.aln`. A parser should not require the literal
`CLUSTAL W` title.

Each block has one sequence line per sequence, an optional consensus line,
and a blank line. The first block of `clustalw.aln`:

```text
CLUSTAL W (1.81) multiple sequence alignment


gi|4959044|gb|AAD34209.1|AF069      MENSDSNDKGSDQSAAQRRSQMDRLDREEAFYQFVNNLSEEDYRLMRDNN 50
gi|671626|emb|CAA85685.1|           ---------MSPQTETKASVGFKAGVKEYKLTYYTPEYETKDTDILAAFR 41
                                              * *: ::    :.   :*  :  :. : . :*  ::   .
```

Each sequence line has the sequence name, padding, the aligned fragment, and
in some outputs an optional trailing integer. In `clustalw.aln` the trailing
numbers (`50` and `41` here, then `100` and `65` in the next block) are the
cumulative counts of residues in each sequence, not alignment column
positions. The first sequence has 50 residues after one block; the second has
41 because it began with nine gaps. The last block of `clustalw.aln` ends
with `V 600` on the first sequence and a bare `-` with no count on the second.

The consensus line uses spaces under the sequence columns. In protein
alignments `*` marks a column with a single fully conserved residue, `:`
marks strongly similar properties (PAM 250 score above 0.5), `.` marks weakly
similar properties (PAM 250 score 0.5 or below), and a space means
not conserved. For DNA and RNA alignments only the `*` marks are reliable.
The consensus line can be all spaces (the last block of `clustalw.aln`, the
first blocks of `muscle.aln`, many blocks of `example.aln`), and some files
have no consensus marks at all.

The folder's files differ in block width, sequence count, numbering and
consensus handling:

| File | Seqs | Columns | Block width | Trailing numbers | Consensus line |
|---|---|---|---|---|---|
| `clustalw.aln` | 2 | 601 | 50 | yes | marks, last block blank |
| `example.aln` | 6 | 2122 | 60 | no | marks, many blocks blank |
| `muscle.aln` | 3 | 687 | 60 | no | marks, some blocks blank |
| `opuntia.aln` | 7 | 156 | 50 | no | marks |
| `probcons.aln` | 5 | 101 | 60 | no | marks |
| `promals3d.aln` | 20 | 414 | 70 | no | none |
| `protein.aln` | 20 | 411 | 50 | no | spaces only |

`protein.aln` has a line of spaces after every block where a consensus line
would go; `promals3d.aln` has no consensus lines at all. `probcons.aln` has 5
sequences, a 60-column first block and a 41-column second block, with a
consensus line after each.

### Things a reader must cope with

- **The title and header spacing vary.** `CLUSTAL W`, `MUSCLE`, `PROBCONS` and
  `PROMALS3D` all appear in this folder, and the number of blank lines before
  the first block differs (two in `clustalw.aln`, one in `probcons.aln`).
- **Trailing residue counts are optional.** They can be absent entirely
  (`example.aln`, `opuntia.aln`, `probcons.aln`, `promals3d.aln`,
  `protein.aln`), and in `clustalw.aln` the second sequence has no count in
  the final block. If a line has a third field, check whether it is an
  integer before treating it as sequence.
- **Names can be truncated and padding varies.** `clustalw.aln` and
  `protein.aln` show IDs cut at 30 characters (`gi|4959044|gb|AAD34209.1|AF069`,
  `gi|14150838|gb|AAK54648.1|AF37`); `promals3d.aln` has 25-character
  underscore-separated names such as `gi_13936399_dbj_BAB47196.`; `example.aln`
  and `probcons.aln` use short accessions. The space between name and sequence
  is not a fixed width: the name field is padded to 20 characters in
  `example.aln`, 36 in `clustalw.aln`, 28 in `promals3d.aln`, and 14 in
  `probcons.aln`.
- **Consensus lines may not exist or may be blank.** Do not assume a line
  starting with spaces after a block is a nonempty annotation; in
  `promals3d.aln` there is no consensus line, and in `protein.aln` the line is
  all spaces. Some blocks also contain gaps across all sequences, so a blank
  consensus line can be legitimate.
- **Block widths differ.** Blocks hold 50, 60 or 70 columns depending on the
  writer; the last block is shorter (`probcons.aln` ends at 41 columns,
  `promals3d.aln` at 64). Count columns from the sequence string, not from a
  fixed line length.
- **DNA and protein files share the format.** `example.aln`, `muscle.aln` and
  `opuntia.aln` contain `A C G T -`; the others contain amino-acid letters
  plus `-`. The `:` and `.` consensus marks are defined for protein
  similarity and should not be interpreted for DNA.

## Sources

- [Biopython `Bio.AlignIO.ClustalIO` documentation](https://biopython.org/docs/latest/api/Bio.AlignIO.ClustalIO.html)
  and [`Bio.Align.clustal`](https://biopython.org/docs/latest/api/Bio.Align.clustal.html):
  Clustal parser and writer behaviour, including optional residue counts and
  consensus extraction.
- [EMBOSS Sequence Formats, ClustalW ALN](https://emboss.sourceforge.net/docs/themes/SequenceFormats.html):
  ClustalW alignment format entry.
- [Clustal Omega at EMBL-EBI](https://www.ebi.ac.uk/Tools/msa/clustalo/):
  the Clustal Omega service.
- [Clustal, Wikipedia](https://en.wikipedia.org/wiki/Clustal): the definition
  of `*`, `:`, `.` and blank consensus marks, including the PAM 250 cutoffs.
