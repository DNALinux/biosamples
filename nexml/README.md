# NeXML

NeXML (Vos et al., 2012) is the RDF/XML phyloinformatics exchange schema: linked
OTUs, characters and phylogenies with metadata — designed as a machine-readable upgrade
of NEXUS; used by TreeBASE and phylotastic services.

**Files here (2):**

```text
README.md                                                         6.9 KB
trees.xml                                                         5.1 KB
```

**Where they come from:** `trees.xml` from [Biopython Tests/NeXML](https://github.com/biopython/biopython/tree/master/Tests/NeXML).

**Reference files:** Spec: [nexml.org](https://nexml.org/).

## The format, element by element

`trees.xml` is a NeXML 0.9 document, encoded as XML with an ISO-8859-1
declaration and several namespace bindings:

```xml
<?xml version="1.0" encoding="ISO-8859-1"?>
<nex:nexml 
	version="0.9"
	xml:base="http://example.org/" 
	xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
	xmlns:xml="http://www.w3.org/XML/1998/namespace"
	xsi:schemaLocation="http://www.nexml.org/2009 ../xsd/nexml.xsd"
	xmlns:nex="http://www.nexml.org/2009"
	xmlns:cdao="http://www.evolutionaryontology.org/cdao/1.0/cdao.owl#"
	xmlns:xsd="http://www.w3.org/2001/XMLSchema#"
	xmlns="http://www.nexml.org/2009">	        
```

The default namespace and the `nex:` prefix both resolve to
`http://www.nexml.org/2009`. `xml:base` sets a base URI and
`xsi:schemaLocation` points at a relative `../xsd/nexml.xsd`, which is not
in this folder. The root has an OTU block and a trees block. The five OTUs
carry ids but no labels:

```xml
	<otus id="tax1" label="RootTaxaBlock">
		<otu id="t1"/>
		<otu id="t2"/>
		<otu id="t3"/>
		<otu id="t4"/>
		<otu id="t5"/>
	</otus>
```

The `<trees otus="tax1">` block contains a float tree, an integer tree and
an integer network. The float tree is graph-like: `<node>` elements define
vertices and `<edge>` elements connect them with decimal `length` values:

```xml
		<tree id="tree1" xsi:type="nex:FloatTree" label="tree1">
			<node id="n1" label="n1" root="true"/>
			<node id="n2" label="n2" otu="t1"/>
			<node id="n3" label="n3"/>
			<node id="n4" label="n4" about="#n4">
			    <meta 
			        id="dict1" 
			        property="cdao:has_tag" 
			        content="true" 
			        xsi:type="nex:LiteralMeta"
			        datatype="xsd:boolean"/>
			</node>
			<node id="n5" label="n5" otu="t3"/>
			<edge source="n1" target="n3" id="e1" length="0.34534"/>			
			<edge source="n1" target="n2" id="e2" length="0.4353"/>
			<edge source="n3" target="n4" id="e3" length="0.324"/>
			<edge source="n4" target="n5" id="e5" length="0.234"/>
```

`root="true"` marks `n1` as the root. Terminal nodes point to an OTU with
`otu="t1"` and so on; internal nodes (`n1`, `n3`, `n4`, `n7`) have no
`otu` attribute. Node `n4` carries a `<meta>` element with
`xsi:type="nex:LiteralMeta"`, `property="cdao:has_tag"`, `content="true"`
and `datatype="xsd:boolean"`; `about="#n4"` is a relative reference back to
the same node.

The second tree uses `xsi:type="nex:IntTree"` and integer lengths:

```xml
		<tree id="tree2" xsi:type="nex:IntTree" label="tree2">
			<node id="tree2n1" label="n1"/>
			<node id="tree2n2" label="n2" otu="t1"/>
			<node id="tree2n3" label="n3"/>
			<edge source="tree2n1" target="tree2n3" id="tree2e1" length="1"/>			
			<edge source="tree2n1" target="tree2n2" id="tree2e2" length="2"/>
```

It has no `root="true"` attribute; `tree2n1` is the root because no edge
points to it. The third element is a network, not a tree:

```xml
		<network id="tree3" xsi:type="nex:IntNetwork" label="tree2">
			<node id="tree3n1" label="tree3n1"/>
			<node id="tree3n2" label="tree3n2" otu="t1"/>
			<node id="tree3n3" label="tree3n3"/>
			<node id="tree3n4" label="tree3n4"/>
			<node id="tree3n5" label="tree3n5" otu="t3"/>
			<node id="tree3n6" label="tree3n6" otu="t2"/>
			<node id="tree3n7" label="tree3n7"/>
			<node id="tree3n8" label="tree3n8" otu="t5"/>
			<node id="tree3n9" label="tree3n9" otu="t4"/>
```

Its edges include these two into `tree3n6`:

```xml
			<edge source="tree3n4" target="tree3n5" id="tree3e5" length="2"/>
			<edge source="tree3n4" target="tree3n6" id="tree3e6" length="1"/>
			<edge source="tree3n7" target="tree3n6" id="tree3e7" length="1"/> <!-- extra edge -->
```

`tree3n6` has two incoming edges, `tree3e6` and the extra `tree3e7`;
that is what makes this an `IntNetwork` rather than an `IntTree`. The
network's `id` is `tree3` but its `label` is `tree2`, the same label as the
second tree.

### Things a reader must cope with

- **Namespaces and prefixes.** The file binds both `nex:` and the default
  namespace to `http://www.nexml.org/2009`; `cdao:` is used only inside a
  `property` attribute value and points to
  `http://www.evolutionaryontology.org/cdao/1.0/cdao.owl#`, not the
  `purl.obolibrary.org/obo/` URI used in `../cdao/`. A reader must resolve
  prefixes for element names and for metadata property values.
- **Roots may be implied.** Only `tree1` marks a root with `root="true"`.
  In `tree2` and the network, the root is the node with no incoming edge,
  `tree2n1` for the tree. Do not assume a root attribute is present.
- **Identifiers versus labels.** The network has `id="tree3"` and
  `label="tree2"`, duplicating the second tree's label. Use `id` for
  identity; labels are not unique.
- **Edge length types.** `FloatTree` stores decimal strings (`0.34534`);
  `IntTree` and `IntNetwork` store integer strings (`1`, `2`, `3`). No unit
  is given. Edges are directed by `source` and `target`.
- **OTUs and labels.** The OTU block defines only ids (`t1` to `t5`), with
  no taxon labels. Nodes have their own labels (`n1` to `n9`, `tree2n1`
  and so on), and terminal nodes link to an OTU through the `otu`
  attribute, as in `<node id="n2" label="n2" otu="t1"/>`.
- **Metadata and relative IRIs.** A node can point to itself with
  `about="#n4"` and contain a `<meta>` element. `<meta>` is not a simple
  key-value child; it has `xsi:type`, `property`, `content` and `datatype`
  attributes. `xml:base` supplies the base for relative IRIs, and the
  schema location is relative, so the schema is not resolvable from this
  folder alone.
- **Large comments and unused declarations.** The file starts with an XML
  comment referring to a `taxa.xml` that is not here, and contains a long
  comment documenting the trees block. These are comments, not data.

## Sources

- [Vos et al. (2012), NeXML: rich, extensible, and verifiable
  representation of comparative data and metadata, Syst. Biol.
  61:675-689](https://pmc.ncbi.nlm.nih.gov/articles/PMC3376374/): the
  format paper.
- [NeXML repository](https://github.com/nexml/nexml): schemas and tools.
- [Biopython `Bio.Phylo.NeXMLIO` documentation](https://biopython.org/docs/latest/api/Bio.Phylo.NeXMLIO.html)
  and [source](https://github.com/biopython/biopython/blob/master/Bio/Phylo/NeXMLIO.py):
  the reader used with these test files, including its NeXML 0.9 version
  and namespace constants.
- [NeXML, Wikipedia](https://en.wikipedia.org/wiki/NeXML): overview and
  relation to NEXUS, phyloXML and CDAO.
