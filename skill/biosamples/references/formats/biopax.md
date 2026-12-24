# BioPAX

BioPAX (Biological Pathway Exchange, 2005–2011) models pathways in OWL/RDF —
metabolic, regulatory and signalling; BioPAX L3 is the current level. Paxtools,
PathwayCommons, Reactome RDF and Cytoscape's BioPAX apps read it.

**Files here (3):**

```text
README.md                                                         6.3 KB
biopax3-short-metabolic-pathway.owl                              30.0 KB
hcyc.owl                                                          2.0 KB
```

**Where they come from:** `biopax3-short-metabolic-pathway.owl`, `hcyc.owl` from [Paxtools test resources](https://github.com/BioPAX/Paxtools/tree/master/paxtools-core/src/test/resources/L3).

**Reference files:** Spec: [Biopax spec](https://biopax.org/) (biopax.org).

## The format, RDF/XML resources

A BioPAX file is RDF/XML, usually serialized as an OWL ontology. The root is
`<rdf:RDF>` with namespace declarations and an `owl:Ontology` element that imports the
BioPAX Level 3 vocabulary:

```xml
<rdf:RDF
    xmlns="http://www.biopax.org/examples/myExample#"
    xmlns:bp="http://www.biopax.org/release/biopax-level3.owl#"
    xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"
    xmlns:xsd="http://www.w3.org/2001/XMLSchema#"
    xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#"
    xmlns:owl="http://www.w3.org/2002/07/owl#"
    xmlns:p1="http://www.owl-ontologies.com/assert.owl#"
  xml:base="http://www.biopax.org/examples/myExample#">
  <owl:Ontology rdf:about="">
    <owl:imports rdf:resource="http://www.biopax.org/release/biopax-level3.owl"/>
  </owl:Ontology>
```

Each BioPAX class is an XML element in the `bp:` namespace and each property is a child
element. The large file, `biopax3-short-metabolic-pathway.owl`, has 16 top-level
resources and 50 `rdf:ID` attributes across the nested tree. Its first resource is a
protein with a display name, an xref and an entity reference:

```xml
<bp:Protein rdf:ID="Protein_54">
  <bp:standardName rdf:datatype="http://www.w3.org/2001/XMLSchema#string"
  >GLK</bp:standardName>
  <bp:displayName rdf:datatype="http://www.w3.org/2001/XMLSchema#string"
  >glucokinase</bp:displayName>
  <bp:xref>
    <bp:UnificationXref rdf:ID="SwissProtTrEMBL_P46880">
      <bp:id rdf:datatype="http://www.w3.org/2001/XMLSchema#string"
      >P46880</bp:id>
      <bp:comment rdf:datatype="http://www.w3.org/2001/XMLSchema#string"
      >PMID: 15608167</bp:comment>
      <bp:db rdf:datatype="http://www.w3.org/2001/XMLSchema#string"
      >uniprot</bp:db>
    </bp:UnificationXref>
  </bp:xref>
  <bp:entityReference>
    <bp:ProteinReference rdf:ID="ProteinReference_15">
      <bp:xref rdf:resource="#SwissProtTrEMBL_P46880"/>
```

The rest of the protein reference adds a sequence string, a name, a display name, a
standard name and an organism `BioSource` for `Escherichia coli` (taxon 562), all
nested inside the `ProteinReference`.

The top-level resource classes in this file are `Pathway`, `Protein`, `SmallMolecule`,
`SmallMoleculeReference`, `ChemicalStructure`, `BiochemicalReaction`,
`BiochemicalPathwayStep`, `Stoichiometry`, `UnificationXref` and `PublicationXref`; the
`Pathway` holds a `pathwayOrder` of steps, and the steps point to reactions and the
next step.

`hcyc.owl` is a smaller, flat example with 7 top-level resources: one `owl:Ontology`,
four `SmallMoleculeReference` and two `SmallMolecule`. It uses `rdf:about` rather than
`rdf:ID`:

```xml
<bp:SmallMolecule rdf:about="SM1">
 <bp:entityReference rdf:resource="SMR1" />
 <bp:displayName rdf:datatype = "xs:string">SM1</bp:displayName>
</bp:SmallMolecule>

<bp:SmallMoleculeReference rdf:about="SMR1"> 
 <bp:displayName rdf:datatype = "xs:string">SMR1</bp:displayName>
 <bp:memberEntityReference rdf:resource="B" />
 <bp:memberEntityReference rdf:resource="A" />
</bp:SmallMoleculeReference>
```

Its `xml:base` is `http://biocyc.org/biopax/biopax-level3#`, so the relative
`rdf:about` values resolve against that base. The file's own comment says it is
modified, simplified HumanCyc test data, and it includes a long XML comment explaining
the test case for dangling `memberEntityReference` links.

### Things a reader must cope with

- **RDF/XML structure, not a flat record.** Properties are nested elements, blank nodes
  are implicit in nested resources, and an entity can be split across a reference and
  its `entityReference` resource. A generic XML reader sees many elements with the
  same local names in different classes.
- **`rdf:ID` versus `rdf:about`.** The large file identifies resources with `rdf:ID`
  plus `xml:base` and refers to them with `rdf:resource="#id"`; `hcyc.owl` uses
  `rdf:about` with relative names against its own `xml:base`. Both forms must be
  resolved against the document base, and an `rdf:ID` must be unique in the document.
- **Namespaces and prefixes.** The BioPAX vocabulary is
  `http://www.biopax.org/release/biopax-level3.owl#`, but the files declare different
  prefixes (`bp:` in both, `xsd` in one and `xs` in the other) and unused namespaces
  such as `p1`. `hcyc.owl` also has spaces around `=` in `rdf:datatype = "xs:string"`.
- **The ontology import is a reference, not included content.** Both files import
  `http://www.biopax.org/release/biopax-level3.owl`; opening the file offline requires
  the class definitions from elsewhere. The `Pathway` and other objects use only a
  subset of Level 3.
- **Comments and formatting.** Both files contain XML comments and unusual tag line
  breaks with text immediately after `>`, such as `<bp:standardName ...>` followed by
  text on the next line. Stripping whitespace can alter literal values; validate
  against the XML parser's character data.
- **Test-oriented fixtures.** `hcyc.owl` is deliberately set up to test reference
  cleanup and dangling links; it is not a complete pathway. The large file exercises a
  short metabolic pathway with a single protein and two reactions.

## Sources

- [BioPAX](https://biopax.org/): overview of the Biological Pathway Exchange format and
  levels.
- [BioPAX Level 3 specification](https://biopax.org/release/biopax-level3-documentation.pdf):
  class definitions, properties and ontology semantics.
- [RDF/XML syntax specification](https://www.w3.org/TR/rdf-syntax-grammar/): RDF/XML
  serialization, `rdf:ID`, `rdf:about` and `xml:base`.
- [Paxtools test resources](https://github.com/BioPAX/Paxtools/tree/master/paxtools-core/src/test/resources/L3):
  origin of both files.
