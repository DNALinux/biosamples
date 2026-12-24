# phyloXML

phyloXML (Han & Zmasek, 2009) is an XML schema for phylogenetic trees where each
node can carry annotations (taxonomy, gene names, confidence, geometry) — used by the
NCBI taxplot and Biopython's PhyloXMLIO to round-trip annotated trees.

**Files here (4):**

```text
README.md                                                         7.4 KB
apaf.xml                                                         39.7 KB
example.xml                                                       0.9 KB
phyloxml_examples.xml                                            15.5 KB
```

**Where they come from:** `example.xml`, `phyloxml_examples.xml`, `apaf.xml` from [Biopython Tests/PhyloXML](https://github.com/biopython/biopython/tree/master/Tests/PhyloXML).

**Reference files:** Spec: [phyloXML XML schema](http://www.phyloxml.org/) and the 2009 BMC Evolutionary Biology paper.

## The format, element by element

phyloXML is an XML vocabulary whose root `<phyloxml>` holds one or more
`<phylogeny>` elements. A phylogeny contains a nested `<clade>` tree; a clade
can carry a `<name>`, a branch length, and annotations such as taxonomy,
sequences, confidence, distribution and date.

`example.xml` is a complete 24-line file with one phylogeny and a prefixed
namespace:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<phy:phyloxml xmlns:phy="http://www.phyloxml.org">
  <phy:phylogeny rooted="true">
    <phy:name>example from Prof. Joe Felsenstein's book "Inferring Phylogenies"</phy:name>
    <phy:description>phyloXML allows to use either a "branch_length" attribute or element to indicate branch lengths.</phy:description>
    <phy:clade>
      <phy:clade>
        <phy:branch_length>0.06</phy:branch_length>
        <phy:clade>
          <phy:name>A</phy:name>
          <phy:branch_length>0.102</phy:branch_length>
        </phy:clade>
```

The remaining clades hold `B` (0.23) and `C` (0.4), and the inner clade's
own branch length is 0.06. Here every branch length is a child element.
`phyloxml_examples.xml` opens with the same tree written with a default
namespace and with `branch_length` as an attribute:

```xml
<phyloxml xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
   xsi:schemaLocation="http://www.phyloxml.org http://www.phyloxml.org/1.10/phyloxml.xsd"
   xmlns="http://www.phyloxml.org">
   <phylogeny rooted="true">
      <name>example from Prof. Joe Felsenstein's book "Inferring Phylogenies"</name>
      <description>phyloXML allows to use either a "branch_length" attribute or element to indicate branch lengths.</description>
      <clade>
         <clade branch_length="0.06">
            <clade branch_length="0.102">
               <name>A</name>
            </clade>
```

`phyloxml_examples.xml` contains 14 `<phylogeny>` elements. The third repeats
the tree with a bootstrap confidence:

```xml
      <name>same example, with support of type "bootstrap"</name>
      <clade>
         <clade branch_length="0.06">
            <name>AB</name>
            <confidence type="bootstrap">89</confidence>
            <clade branch_length="0.102">
               <name>A</name>
            </clade>
```

Every `<confidence>` carries a `type` attribute, such as `bootstrap`,
`probability` or `unknown`. Other phylogenies show `<taxonomy>` with
`<scientific_name>`, `<code>`, `<id provider="NCBI">`, `<rank>` and
`<common_name>`; sequences with `<symbol>`, `<accession source="UniProtKB">`,
`<name>`, `<mol_seq>` and `<annotation ref="GO:...">`; gene duplication
events as `<events><speciations>1</speciations></events>`; sequence
relations such as `<sequence_relation id_ref_0="x" id_ref_1="y"
type="paralogy"/>`; distributions with WGS84 `<point>` coordinates; dates
such as `<date unit="mya"><value>425</value><minimum>416.0</minimum>`; and
`<property>` elements such as:

```xml
<property datatype="xsd:integer" ref="NOAA:depth" applies_to="clade" unit="METRIC:m"> 1200 </property>
```

One phylogeny is a network (`rooted="false"`): its clades carry `id_source`
attributes and a `<clade_relation id_ref_0="b" id_ref_1="c"
type="network_connection"/>` adds the connection. After the last phylogeny,
the root also holds a block in a different namespace:

```xml
   <align:alignment xmlns:align="http://example.org/align">
      <seq name="A">acgtcgcggcccgtggaagtcctctcct</seq>
      <seq name="B">aggtcgcggcctgtggaagtcctctcct</seq>
      <seq name="C">taaatcgc--cccgtgg-agtccc-cct</seq>
   </align:alignment>
```

`apaf.xml` is a single rooted phylogeny with 61 `<clade>` elements and 60
`<branch_length>` elements; the root clade has none. It has 31 named
terminal clades such as `22_MOUSE` and `Apaf-1_HUMAN`, each with a
`<taxonomy><code>...</code></taxonomy>` and a `<sequence>` containing a
`<domain_architecture>`. There are 202 `<domain>` elements in all, named
`CARD`, `NB-ARC`, `WD40`, `Death`, `DED`, `TPR_1` and others:

```xml
<clade>
   <name>22_MOUSE</name>
   <branch_length>0.05998</branch_length>
   <taxonomy>
      <code>MOUSE</code>
   </taxonomy>
   <sequence>
      <domain_architecture length="1249">
         <domain from="6" to="90" confidence="7.0E-26">CARD</domain>
         <domain from="109" to="414" confidence="7.2E-117">NB-ARC</domain>
         <domain from="605" to="643" confidence="2.4E-6">WD40</domain>
```

### Things a reader must cope with

- **Two namespace styles.** `example.xml` binds the prefix `phy:`;
  `phyloxml_examples.xml` and `apaf.xml` use a default
  `xmlns="http://www.phyloxml.org"`. Match by namespace URI, not by literal
  prefix or bare tag name.
- **Two ways to write a branch length.** A clade can have
  `<branch_length>0.06</branch_length>` as a child or
  `branch_length="0.06"` as an attribute. Both occur in this folder.
- **Multiple phylogenies and foreign elements.** `phyloxml_examples.xml`
  has 14 `<phylogeny>` elements plus one `<align:alignment>` element under
  the root. Iterate over phylogenies; a strict validator may reject the
  foreign block.
- **Partial annotations.** In `apaf.xml`, internal nodes have no name and
  only terminal clades have taxonomy and sequence. Taxonomy may hold only
  `<code>`; sequences may hold only a `<domain_architecture>`, with no
  sequence letters.
- **Confidence types vary.** `apaf.xml` has 29 `<confidence type="unknown">`
  elements with values such as `89.0`, `32.0` and `100.0`. They resemble
  bootstrap percentages, but the type is declared `unknown`; do not assume
  they are bootstrap support.
- **Networks and relations.** The `rooted="false"` example connects nodes
  through `id_source` and a `<clade_relation>`. `<property>` can appear
  inside a clade or at phylogeny level with `id_ref`, and its
  `datatype="xsd:integer"` value does not need an `xmlns:xsd` declaration.
- **Line endings.** `phyloxml_examples.xml` is UTF-8 with CRLF line endings;
  the other two are ASCII with LF.

## Sources

- [phyloXML home and XML schema](https://www.phyloxml.org/) and the
  [1.10 schema](https://www.phyloxml.org/1.10/phyloxml.xsd): element and
  attribute definitions, including both branch-length forms.
- [Han & Zmasek (2009), phyloXML: XML for evolutionary biology and
  comparative genomics, BMC Bioinformatics 10:356](https://pmc.ncbi.nlm.nih.gov/articles/PMC2774328/):
  the format paper.
- [Biopython `Bio.Phylo.PhyloXMLIO` documentation](https://biopython.org/docs/latest/api/Bio.Phylo.PhyloXMLIO.html)
  and [source](https://github.com/biopython/biopython/blob/master/Bio/Phylo/PhyloXMLIO.py):
  reading these files with Bio.Phylo.
- [PhyloXML, Wikipedia](https://en.wikipedia.org/wiki/PhyloXML): overview
  and comparison with Newick and NeXML.
