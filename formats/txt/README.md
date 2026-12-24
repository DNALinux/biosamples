# Plain text records

A grab-bag of plain-text artifacts used in bioinformatics teaching: a raw nucleotide
dump without headers (`.txt`), lists of PCR primers, numbered sequence output (pMOSBlue
plasmid numbering) and an in-file template of primer3 input fields.

**Files here (5):**

```text
NC2033.txt                                                        0.4 KB
README.md                                                         3.4 KB
pMOSBlue.txt                                                      0.2 KB
primers.txt                                                       0.3 KB
readme.txt                                                        0.0 KB
```

**Where they come from:** `NC2033.txt`, `primers.txt`, `pMOSBlue.txt`, `readme.txt` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples) (the primer3 template moved to `primer3/`).

**Reference files:** None — these are teaching snippets, not standardised formats.

## The format, file by file

These files share only the `.txt` extension and plain-text encoding; each has its own
layout.

`NC2033.txt` is a raw sequence dump in 9 lines, 433 bytes. After removing whitespace it
is 423 bases, all lowercase `a`, `c`, `g`, `t`. There is no FASTA `>` header and no
line-length convention: lines have 19, 60, 61, 50, 50, 50, 50, 50 and 34 characters.
Line 3 contains a single space:

```text
atggacgtaacgttacctc
atcatgtggtagaagatattcttgaacgacttcctgtaaaaacactccgtaaattcaaat
gcgtttgtagcacatggagatccactatagactcacaacgtttcaaggat agacatatga
```

`pMOSBlue.txt` shows sequence with 1-based positions in the left column. The three
blocks start at 1, 61 and 121, and each block of bases is grouped in tens with spaces.
The last block has 20 bases, so the sequence is 140 bases long:

```text
1  ATGACCATGA TTACGCCAAG CTCTAATACG ACTCACTATA GGGAAAGCTT GCATGCCTGC

61  AGGTCGACTC TAGAGGATCT ACTAGTCATA TGGATATCGG ATCCCCGGGT ACCGAGCTCG

121 AATTCACTGG CCGTCGTTTT
```

`primers.txt` has 9 primer lines, each written as `5'-...-3'` with the bases grouped
in threes. Without spaces the primers are 23 to 28 bases long. One line has a space
before the closing tag:

```text
5'-TCT AGA ACT AGT GGA TC-3'
5'-GTG TGG AAT TGT GAG CGG -3'
```

The file gives no primer names, so lines are identified only by order.

`readme.txt` is one 20-byte line, `It is a fake text! `, including a trailing space
before the newline.

### Things a reader must cope with

- **Spaces inside sequence lines.** `NC2033.txt` has one internal space and
  `primers.txt` uses spaces as group separators; strip whitespace before counting or
  comparing bases.
- **Case differs.** `NC2033.txt` is lowercase and `pMOSBlue.txt` and `primers.txt` are
  uppercase; normalise case when comparing.
- **Position numbering is not a sequence line.** In `pMOSBlue.txt` only the lines
  beginning with `1`, `61` and `121` carry coordinates, and blank lines separate
  blocks. Splitting on whitespace yields a number followed by sequence chunks.
- **Annotations are part of the text.** `5'-` and `-3'` are literal characters in
  `primers.txt`; the trailing space in the fifth line is easy to miss.
- **Not documentation.** `readme.txt` contains only the sentence above and no
  description of the other files.

## Sources

- [Py4Bio sample files](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples):
  origin of `NC2033.txt`, `pMOSBlue.txt`, `primers.txt` and `readme.txt`.
- No external specification applies; these are teaching snippets rather than a
  standard format.
