# OBO ontologies

OBO Flat File Format is the ontology syntax (Horrocks/OBOFoundry founders, 2001)
used by the Gene Ontology and most OBO Foundry ontologies: stanza headers (`[Term]`,
`id:`, `name:`, `is_a:`, `def:`) in a readable key-value layout. Used by owltools,
robot, goatools, Network Analizer (Cytoscape) and every tool that loads GO.

**Files here (2):**

```text
README.md                                                         5.1 KB
go-basic.obo                                                    30.73 MB
```

**Where they come from:** Full `go-basic.obo` (the gene ontology, ~32 MB) from [Gene Ontology Consortium downloads](http://purl.obolibrary.org/obo/go/go-basic.obo).

**Reference files:** No reference/index file. Specification: [OBOLanguage / oboformat](https://owlcollab.github.io/oboformat/).

## The format, header and stanzas

An OBO file is a header of unindented `tag: value` lines, followed by stanzas
separated by blank lines. Each stanza begins with a bracketed type, `[Term]` or
`[Typedef]`, and holds one frame of tags. `go-basic.obo` is 32,227,785 bytes and
571,355 lines. The first 49 lines are the header; the rest are 48,340 `[Term]` stanzas
and 5 `[Typedef]` stanzas, with one blank line between stanzas.

Header lines declare the syntax version, release, subsets and identifier namespaces:

```text
format-version: 1.2
data-version: releases/2026-07-26
subsetdef: goslim_generic "Generic GO slim"
default-namespace: gene_ontology
idspace: EC http://purl.uniprot.org/enzyme/ 
...
ontology: go
property_value: dc:title "Gene Ontology" xsd:string
property_value: owl:versionInfo "2026-07-26" xsd:string
```

The first term is a complete frame:

```text
[Term]
id: GO:0000001
name: mitochondrion inheritance
namespace: biological_process
def: "The distribution of mitochondria, including the mitochondrial genome, into daughter cells after mitosis or meiosis, mediated by interactions between mitochondria and the cytoskeleton." [GOC:mcc, PMID:10873824, PMID:11389764]
synonym: "mitochondrial inheritance" EXACT []
is_a: GO:0048308 ! organelle inheritance
is_a: GO:0048311 ! mitochondrion distribution
```

`id` is the GO identifier; `name` and `namespace` are the term label and one of the
three GO namespaces; `def` has a quoted definition followed by a bracketed list of
database references; `synonym` carries a scope token such as `EXACT` and an optional
xref list; `is_a` gives a parent GO identifier. Text after `!` is a comment to end of
line and is not part of the value. The obsolete terms show the other common tags:

```text
[Term]
id: GO:0000002
name: obsolete mitochondrial genome maintenance
namespace: biological_process
...
is_obsolete: true
```

and GO:0000003 adds `replaced_by: GO:0022414`. Other repeated tags in the file include
`relationship` (`relationship: part_of GO:0005829 ! cytosol`,
`relationship: regulates GO:0006310 ! DNA recombination`), `alt_id`, `xref`
(`xref: EC:2.5.1.30`), `subset`, `consider`, `comment` and `property_value`.

The five `[Typedef]` stanzas define relations used in `relationship` and `is_a` lines:

```text
[Typedef]
id: part_of
name: part of
namespace: external
xref: BFO:0000050
is_transitive: true
```

The others are `regulates`, `positively_regulates`, `negatively_regulates` and
`has_ontology_root_term`; the regulating typedefs carry `holds_over_chain` and `is_a`
tags.

### Things a reader must cope with

- **Frames are delimited by blank lines, not braces.** A stanza ends at the next empty
  line; tags can repeat, and their order is not fixed. Parse one stanza at a time
  rather than line by line.
- **Comments and trailing spaces.** `!` begins a comment in values, and some header
  lines such as `idspace` lines end with a trailing space. Strip comments before
  interpreting identifiers and strip whitespace on values.
- **Quoted values contain escapes and lists.** `def` and `synonym` values are quoted;
  the format allows `\"` and `\\` escapes, though this file has no escaped quotes. The
  bracketed list after a definition holds comma-separated xrefs, and `synonym` has a
  scope token (`EXACT`, `RELATED`, `NARROW`, `BROAD` here) before its xref list.
- **Obsolete terms remain in the file.** About 10,248 stanzas have `is_obsolete: true`;
  they can also carry `replaced_by`, `consider` and `alt_id`. Tools must decide
  whether to follow or filter them, and `alt_id` aliases point to the same term.
- **Not every numeric ID exists.** The sequence jumps, for example GO:0000003 is
  followed by GO:0000005, and some terms were merged or deleted. Do not index terms by
  arithmetic position.
- **A large ontology, not a table.** The file is 30.73 MB and 571,355 lines; streaming
  parsers avoid loading all frames as XML.

## Sources

- [OBO Flat File Format Specification, version 1.4](https://owlcollab.github.io/oboformat/doc/GO.format.obo-1_4.html):
  header, stanzas, tag syntax, quoting, comments, escaping and typedefs.
- [OBO format documentation](https://owlcollab.github.io/oboformat/): index of the
  current specification and related tools.
- [Gene Ontology downloads](http://purl.obolibrary.org/obo/go/go-basic.obo): source of
  `go-basic.obo`, with `data-version` dated 2026-07-26.
