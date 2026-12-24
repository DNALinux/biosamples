# CDAO

CDAO (Comparative Data Analysis Ontology) is the RDF/XML vocabulary backing
evolutionary analyses in Bio* toolkits and TreeBASE exports; `test.cdao` is a working
instance.

**Files here (2):**

```text
README.md                                                         6.8 KB
test.cdao                                                        65.7 KB
```

**Where they come from:** From [Biopython Tests/CDAO](https://github.com/biopython/biopython/tree/master/Tests/CDAO).

**Reference files:** Spec: [CDAO](https://github.com/evoinformatics/CDAO) ontology documentation.

## The format, triple by triple

`test.cdao` is RDF in Turtle syntax, not RDF/XML: it starts with `@prefix`
lines and has one triple per line ending in `.`. It contains 960 triples.

```text
@prefix obo: <http://purl.obolibrary.org/obo/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix cdao: <http://purl.obolibrary.org/obo/cdao.owl#> .
<http://purl.obolibrary.org/obo/cdao.owl#> rdf:type owl:Ontology .
<tree0000001#tree0000001> rdf:type obo:CDAO_0000110 .
<tree0000001#tree0000001> obo:CDAO_0000148 <tree0000001#node0000001> .
<tree0000001#node0000001> rdf:type obo:CDAO_0000026 .
<tree0000001#node0000001> obo:CDAO_0000200 <tree0000001#tree0000001> .
<tree0000001#node0000002> rdf:type obo:CDAO_0000026 .
<tree0000001#node0000002> obo:CDAO_0000200 <tree0000001#tree0000001> .
<tree0000001#edge0000001> rdf:type obo:CDAO_0000139 .
<tree0000001#edge0000001> obo:CDAO_0000200 <tree0000001#tree0000001> .
<tree0000001#edge0000001> obo:CDAO_0000201 <tree0000001#node0000001> .
<tree0000001#edge0000001> obo:CDAO_0000209 <tree0000001#node0000002> .
<tree0000001#node0000002> obo:CDAO_0000143 <tree0000001#edge0000001> .
<tree0000001#node0000002> obo:CDAO_0000179 <tree0000001#node0000001> .
<tree0000001#node0000001> obo:CDAO_0000177 <tree0000001#edge0000001> .
<tree0000001#edge_annotation0000001> rdf:type obo:CDAO_0000046 .
<tree0000001#edge0000001> obo:CDAO_0000193 <tree0000001#edge_annotation0000001> .
<tree0000001#edge_annotation0000001> obo:CDAO_0000215 "1.0"^^<http://www.w3.org/2001/XMLSchema#decimal> .
```

The classes and properties are numeric CDAO terms. Using the labels from the
CDAO ontology, the triples above say:

| Term | Ontology label | Role in this file |
|---|---|---|
| `CDAO_0000110` | Tree | the single tree |
| `CDAO_0000026` | AncestralNode | 39 internal nodes |
| `CDAO_0000108` | TerminalNode | 33 leaves |
| `CDAO_0000139` | DirectedEdge | 71 parent-to-child edges |
| `CDAO_0000138` | TU | taxonomic units, 33 of them |
| `CDAO_0000046` | EdgeLength | edge annotation object |
| `CDAO_0000148` | has_Root | tree to its root node |
| `CDAO_0000200` | belongs_to_Tree | node or edge to the tree |
| `CDAO_0000201` | has_Parent_Node | edge to its parent node |
| `CDAO_0000209` | has_Child_Node | edge to its child node |
| `CDAO_0000143` | belongs_to_Edge_as_Child | child node to its incoming edge |
| `CDAO_0000179` | has_Parent | child node to its parent node |
| `CDAO_0000177` | belongs_to_Edge_as_Parent | parent node to its outgoing edge |
| `CDAO_0000187` | represents_TU | terminal node to its taxonomic unit |
| `CDAO_0000193` | has_Annotation | edge to its length annotation |
| `CDAO_0000215` | has_Value | annotation to the decimal length |

The tree is `tree0000001`; its root is `node0000001` through `has_Root`.
There are 72 nodes (39 ancestral and 33 terminal) and 71 edges. Every edge
has an `EdgeLength` annotation, and all 71 values are `"1.0"` with datatype
`xsd:decimal`. Leaves point to 33 TUs whose labels are species names:

```text
<tree0000001#tu0000001> rdf:type obo:CDAO_0000138 .
<tree0000001#node0000012> obo:CDAO_0000187 <tree0000001#tu0000001> .
<tree0000001#tu0000001> rdf:label "Bos taurus" .
<tree0000001#node0000012> rdf:type obo:CDAO_0000108 .
```

The 33 labels run from `Bos taurus` and `Gazella dorcas` to `Macropus
eugenii`, `Bettongia penicillata` and `Pseudocheirus peregrinus`. There are
no internal node labels, support values or non-unit branch lengths.

### Things a reader must cope with

- **Turtle, not RDF/XML.** Despite the `.cdao` extension and the intro
  above, the file uses Turtle (`@prefix`, `<...>`, one triple per line).
  Parse it with a Turtle-capable RDF library or write a small triple
  parser; an RDF/XML parser rejects it.
- **Numeric ontology terms.** The predicates and classes are opaque ids
  such as `obo:CDAO_0000026`; their meanings come only from the CDAO
  ontology. The `cdao:` prefix is declared but never used in the file; the
  terms are written with the `obo:` prefix.
- **Relative IRIs.** Tree, node, edge and TU resources are relative IRIs
  such as `<tree0000001#node0000001>`. The file has no `@base`, so absolute
  IRIs depend on the base URI supplied by the parser (Biopython uses a
  `file://` URI for the file).
- **Redundant reciprocal triples.** Each edge connection is recorded from
  both sides: the edge has `has_Parent_Node` and `has_Child_Node`, the
  child has `belongs_to_Edge_as_Child` and `has_Parent`, and the parent has
  `belongs_to_Edge_as_Parent`. A graph query must not count each edge
  twice.
- **Branch lengths are annotations.** The edge itself has no length
  property; it points through `has_Annotation` to an `EdgeLength` node
  whose `has_Value` is `"1.0"^^xsd:decimal`. All 71 lengths in this file
  are identical, so edge length carries no variation; the tree topology
  and the 33 species labels are the information present.
- **Non-binary nodes.** Of the 39 ancestral nodes, 32 have two child edges
  and 7 have only one child edge (`node0000002`, `node0000009`,
  `node0000015`, `node0000043`, `node0000047`, `node0000058`,
  `node0000061`). A reader that assumes every internal node bifurcates
  will misread the tree.
- **Label predicate.** Taxonomic labels use `rdf:label` (namespace
  `rdf`), not the more usual `rdfs:label`. A consumer looking only for
  `rdfs:label` will find none of the 33 species names.

## Sources

- [CDAO ontology](https://purl.obolibrary.org/obo/cdao.owl) and its
  [source repository](https://github.com/evoinfo/cdao): the class and
  property ids used above, including Tree, AncestralNode, TerminalNode,
  DirectedEdge, TU, EdgeLength and the property labels.
- [Prosdocimi et al. (2009), Initial implementation of a comparative data
  analysis ontology, Evol. Bioinform. Online 5:47-66](https://pmc.ncbi.nlm.nih.gov/articles/PMC2747124/):
  the ontology paper.
- [Chisham et al. (2011), CDAO-store: ontology-driven data integration for
  phylogenetic analysis, BMC Bioinformatics 12:98](https://pmc.ncbi.nlm.nih.gov/articles/PMC3101187/):
  an application of the ontology to tree data.
- [Biopython `Bio.Phylo.CDAOIO` documentation](https://biopython.org/docs/latest/api/Bio.Phylo.CDAOIO.html)
  and [source](https://github.com/biopython/biopython/blob/master/Bio/Phylo/CDAOIO.py):
  Turtle input as the default parse format and the graph-to-tree traversal.
