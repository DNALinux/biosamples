# Clustal dendrograms

.dnd files are the Newick-style guide trees CLUSTAL writes to steer progressive
alignment (and NJPlot exports). BioPython used to call them 'clustal dendrograms';
Bio.AlignIO can round-trip them.

**Files here (3):**

```text
README.md                                                         4.1 KB
conglycinin.dnd                                                   0.1 KB
input4align.dnd                                                   0.1 KB
```

**Where they come from:** `conglycinin.dnd`, `input4align.dnd` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** Format reference: ClustalW manual, NJPlot documentation.

## The format, as written by Clustal

Both `.dnd` files are Newick trees: parentheses group descendants, commas
separate siblings, `:number` gives a branch length and `;` ends the tree.
Unlike the files in `../newick/`, these are spread over several lines, with
no indentation and no internal node labels.

`input4align.dnd` is 7 lines and 4 taxa:

```text
(
(
AGA92859.1:0.04009,
AAH03888.1:0.02595)
:0.01993,
AML31452.1:0.04676,
BAE71953.1:0.12566);
```

Read as one string, the tree is `((AGA92859.1:0.04009,AAH03888.1:0.02595)
:0.01993,AML31452.1:0.04676,BAE71953.1:0.12566);`. The root has three
children: the inner pair `AGA92859.1` and `AAH03888.1` with internal branch
length 0.01993, plus the two single leaves `AML31452.1` and `BAE71953.1`.
There is no branch length on the root.

`conglycinin.dnd` is 10 lines and 5 taxa:

```text
(
(
NP_001304231.1:0.06417,
XP_017433627.1:0.06596)
:0.10485,
(
KHN02730.1:0.00148,
BAE02726.1:0.00013)
:0.15085,
KYP75005.1:0.18138);
```

Its root again has three children: two pairs, `(NP_001304231.1,
XP_017433627.1)` with branch length 0.10485 and `(KHN02730.1,
BAE02726.1)` with branch length 0.15085, plus the leaf `KYP75005.1`.
The leaves are protein accession numbers with a version suffix. Neither
file has a tree name, support value, root indicator or internal label.

### Things a reader must cope with

- **Whitespace splits tokens.** Every `(`, `)`, comma and branch length in
  these files can land on its own line. Notice that the internal branch
  length follows a closing parenthesis on the next line:
  `AAH03888.1:0.02595)` then `:0.01993,`. A parser must ignore newlines
  and whitespace between tokens instead of reading line by line. The
  Newick standard only forbids blanks inside a name or branch length.
- **Trifurcating roots.** Both files end in a three-way split at the root.
  This is the usual way to write an unrooted binary tree as a rooted
  Newick tree; do not treat the three-way root as a true polytomy with
  support for a root split.
- **No labels or support.** Internal nodes are unnamed and there are no
  bootstrap or posterior values. These are guide trees, not annotated
  phylogenetic estimates; the only information is topology and branch
  lengths.
- **Underscores in accession names.** `NP_001304231.1` and
  `XP_017433627.1` contain underscores. The Newick standard says `_`
  stands for a blank when read, so a strict reader could turn the
  accession into `NP 001304231.1`; readers vary. Bio.Phylo keeps the
  underscore.
- **Branch length units.** All lengths carry five decimal places
  (`0.00013` to `0.18138`), but the files do not state a unit. The root
  itself has no branch length.
- **One tree per file.** Each file contains a single tree ending in `;`
  plus a final newline; there are no headers before the first `(`.

## Sources

- [The Newick tree format, PHYLIP](https://phylipweb.github.io/phylip/newicktree.html):
  the parenthesis, label, branch-length and semicolon rules, and the
  underscore-as-blank convention.
- [Biopython `Bio.Phylo.NewickIO` documentation](https://biopython.org/docs/latest/api/Bio.Phylo.NewickIO.html):
  reading `.dnd` files as Newick; Bio.Phylo parses both files in this
  folder.
- [Clustal, Wikipedia](https://en.wikipedia.org/wiki/Clustal): background
  on the progressive alignment program that writes guide trees.
- [Py4Bio samples](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples):
  the source listed above for these two files.
