# Newick

Newick (the 'New Hampshire' tree format, agreed 1986) writes a rooted or unrooted
tree as nested parenthesized node names with branch lengths: `((A:0.1,B:0.2)85:0.3,C:0.5)`.
The universal output of IQ-TREE, RAxML, FastTree, MrBayes trees and BEAST; read by
Bio.Phylo, ape/R, dendropy et al.

**Files here (5):**

```text
README.md                                                         6.2 KB
int_node_labels.nwk                                               1.0 KB
neighbor_trees.tre                                                0.5 KB
nj.tre                                                            0.1 KB
upgma.tre                                                         0.1 KB
```

**Where they come from:** `int_node_labels.nwk` from [Biopython Tests/Nexus](https://github.com/biopython/biopython/tree/master/Tests/Nexus); `.tre` files (`nj.tre`, `upgma.tre`, `neighbor_trees.tre`) from [Biopython Tests/TreeConstruction](https://github.com/biopython/biopython/tree/master/Tests/TreeConstruction).

**Reference files:** Formal grammar: the [Newick standard](http://evolution.genetics.washington.edu/phylip/newicktree.html).

## The format, node by node

The whole of `nj.tre` is one tree:

```text
(((Epsilon:0.08531,Delta:0.13691)Inner1:0.23927,Alpha:0.29230)Inner2:0.01421,Beta:0.07477,Gamma:0.17523)Inner3:0.00000;
```

Every Newick tree is built from the same few tokens:

| Token | Meaning | Example from this folder |
|---|---|---|
| `(` ... `)` | descendants of one internal node | `(Beta:0.07477,Gamma:0.17523)` |
| `,` | separates sibling nodes | `Epsilon:...,Delta:...` |
| label | name of a leaf or internal node | `Alpha`, `Inner1` |
| `:number` | branch length below the preceding node | `Alpha:0.29230` |
| `;` | ends the tree | `...Inner3:0.00000;` |

`Epsilon:0.08531` is a leaf named Epsilon with a branch length of 0.08531
to its parent. `)Inner1:0.23927` names the internal node that closes at that
parenthesis and gives the branch length below it. The root `Inner3` here
has three children (`Inner2`, `Beta` and `Gamma`) and an explicit root
branch length of 0.00000. The grammar is recursive: a node is a
parenthesized, comma-separated list of nodes, optionally followed by a name
and a branch length, or a bare name with an optional branch length; a tree
is a node followed by `;`.

| File | Trees | Leaves | Internal names | Notes |
|---|---|---|---|---|
| `nj.tre` | 1 | 5 | `Inner1` to `Inner3` | root has 3 children; 5-decimal lengths |
| `upgma.tre` | 1 | 5 | `Inner1` to `Inner4` | root has 2 children |
| `neighbor_trees.tre` | 4 | 5 | `Inner1` to `Inner4` | one tree per line |
| `int_node_labels.nwk` | 1 | 28 | 27 named internal nodes | 6-decimal lengths; 2 lines |

`neighbor_trees.tre` has four trees, one per line, all with the same five
leaf names (`Epsilon`, `Alpha`, `Gamma`, `Beta`, `Delta`) and the same set
of branch lengths but different groupings. Its first tree is:

```text
((Epsilon:0.11111,Alpha:0.21576)Inner1:0.17196,((Gamma:0.12500,Beta:0.12500)Inner2:0.09076,Delta:0.11111)Inner3:0.06731)Inner4:0.00000;
```

`upgma.tre` is a single rooted binary tree with the same leaves and labels:

```text
((Epsilon:0.11111,Delta:0.11111)Inner1:0.17196,((Gamma:0.12500,Beta:0.12500)Inner2:0.09076,Alpha:0.21576)Inner3:0.06731)Inner4:0.00000;
```

`int_node_labels.nwk` is the large example: 28 terminal taxa, 27 pairs of
parentheses and six decimals on every branch length. Its internal labels are
clade names such as `TT1`, `Taxaceae`, `CP`, `CJ` and `Pinaceae`. It begins:

```text
(((((Cephalotaxus:125.000000,(Taxus:100.000000,Torreya:100.000000)TT1:25.000000)Taxaceae:90.000000,
```

and ends with the root `gymnosperm`, whose branch length is 75.000000:

```text
Pinaceae:66.000000)Coniferales:25.000000,Gink
go:275.000000)gymnosperm:75.000000;
```

### Things a reader must cope with

- **Line breaks inside names.** `int_node_labels.nwk` has only two lines.
  The first ends in `Gink` and the second starts `go:275.000000`, so the two
  lines together form the leaf name `Ginkgo`. The Newick standard says
  whitespace may be inserted except inside a species name or a branch
  length, so this file is irregular. Bio.Phylo joins the lines and reads
  `Ginkgo`; a reader that ends a name at the end of a line sees `Gink` and
  then fails on the next line.
- **Unrooted trees written as rooted.** Newick has no root flag. `nj.tre`
  puts a three-way split at `Inner3` with branch length 0.00000, the usual
  convention for an unrooted binary tree written by arbitrarily rooting it.
  A root branch length is syntactic, not a measured ancestral branch.
  `upgma.tre` and `neighbor_trees.tre` also carry `Inner4:0.00000`.
- **Internal labels are not typed.** The standard allows a name after `)`.
  Bootstrap percentages are often stored in the same position by
  convention, and nothing in Newick distinguishes support values from
  clade names. Here the internal labels are words (`Inner1`, `TT1`,
  `Taxaceae`), not numbers.
- **Multiple trees in one file.** `neighbor_trees.tre` stores four trees as
  four lines, each ending in `;`, with no header or count. Split on `;` and
  read to the end of the file.
- **Names and underscores.** The standard defines a name as any printable
  characters except blanks, colons, semicolons, parentheses and square
  brackets, and says `_` becomes a blank when read. None of the names here
  use blanks, but `Taw+others` contains a `+`.
- **Branch length units are not recorded.** Values range from `0.00000`
  at roots and `0.01421` on an internal branch of `nj.tre` up to
  `225.000000` in `int_node_labels.nwk`; the files do not say whether
  these are substitutions per site, years or another unit.

## Sources

- [The Newick tree format, PHYLIP](https://phylipweb.github.io/phylip/newicktree.html):
  the nested-parenthesis grammar, the characters allowed in a name, the
  underscore-as-blank rule, branch lengths after `:`, internal node names
  after `)`, line continuation, multifurcations and the arbitrariness of
  rooting.
- [Newick format, Wikipedia](https://en.wikipedia.org/wiki/Newick_format):
  background on the 1986 Newick meeting and the format's variants.
- [Biopython `Bio.Phylo.NewickIO` documentation](https://biopython.org/docs/latest/api/Bio.Phylo.NewickIO.html):
  reading these files with Bio.Phylo, including `int_node_labels.nwk` and
  the `.tre` files.
