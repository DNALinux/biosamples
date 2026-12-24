# Newick

Newick (the 'New Hampshire' tree format, agreed 1986) writes a rooted or unrooted
tree as nested parenthesized node names with branch lengths: `((A:0.1,B:0.2)85:0.3,C:0.5)`.
The universal output of IQ-TREE, RAxML, FastTree, MrBayes trees and BEAST; read by
Bio.Phylo, ape/R, dendropy et al.

**Files here (5):**

```text
README.md                                                         1.1 KB
int_node_labels.nwk                                               1.0 KB
neighbor_trees.tre                                                0.5 KB
nj.tre                                                            0.1 KB
upgma.tre                                                         0.1 KB
```

**Where they come from:** `int_node_labels.nwk` from [Biopython Tests/Nexus](https://github.com/biopython/biopython/tree/master/Tests/Nexus); `.tre` files (`nj.tre`, `upgma.tre`, `neighbor_trees.tre`) from [Biopython Tests/TreeConstruction](https://github.com/biopython/biopython/tree/master/Tests/TreeConstruction).

**Reference files:** Formal grammar: the [Newick standard](http://evolution.genetics.washington.edu/phylip/newicktree.html).
