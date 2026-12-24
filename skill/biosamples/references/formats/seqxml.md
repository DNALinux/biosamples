# SeqXML

SeqXML (Schudoma et al., 2012, Bioinformatics) is a lightweight XML equivalent to
FASTA: sequence records with organism, description and rich per-record metadata in
`<seqinfo>` elements; supported natively by Biopython SeqIO.

**Files here (4):**

```text
README.md                                                         7.1 KB
dna_example.xml                                                   3.4 KB
protein_example.xml                                               2.0 KB
rna_example.xml                                                   1.1 KB
```

**Where they come from:** `dna_example.xml`, `protein_example.xml`, `rna_example.xml` from [Biopython Tests/SeqXML](https://github.com/biopython/biopython/tree/master/Tests/SeqXML).

**Reference files:** Spec: the [SeqXML](https://github.com/schudoma/seqxml) description (Bioinformatics 2012).

## The format, entry by entry

Each file has a `<seqXML>` root with attributes naming the source and the
schema version, followed by `<entry>` elements:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<seqXML source="Ensembl" sourceVersion="56" seqXMLversion="0.4" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="http://www.seqxml.org/0.4/seqxml.xsd">
```

The elements have no XML namespace; only the `xsi` prefix for the schema
location is declared. `seqXMLversion="0.4"` matches the `0.4` in the schema
URL. `rna_example.xml` declares version `0.3` and points to
`http://www.seqxml.org/0.3/seqxml.xsd` instead. Biopython's SeqXML reader
checks that the two agree and rejects a mismatch.

An `<entry>` has an `id` attribute and zero or more children. The sequence
element is `<DNAseq>`, `<RNAseq>` or `<AAseq>`; optional children are
`<species>`, `<description>`, `<DBRef>` and `<property>`. The last two
entries of `dna_example.xml` show an entry with metadata and a minimal
entry:

```xml
    <entry id="fake2">
        <species name="Homo sapiens" ncbiTaxID="9606"/>
        <description>some special characters in the description
&lt;tag&gt; &quot;quoted string&quot;</description>
        <DNAseq>AAGGCGTTAAACCC</DNAseq>
    </entry>
    <entry id="minimal">
        <DNAseq>G</DNAseq>
    </entry>
</seqXML>
```

The first entry, `ENSMUSG00000076441`, has a 2460-base `<DNAseq>` element
on one line, a description and a `<DBRef source="UCSC" id="uc008jdu.1"/>`.
`fake1` uses the full IUPAC DNA alphabet from `ACGTMRWSYKVHDBXN.-` (18
characters). `fake2` shows that `<` and `"` in text are XML-escaped, and
`minimal` has only a one-base sequence, with no species or description.

`protein_example.xml` has five entries and uses `<AAseq>`. The first has
412 amino acids, two `<DBRef>` elements (`UniProt` `Q3UEJ7` and `RefSeq`
`NP_031520.1`) and properties including a value-less one:

```xml
        <DBRef source="UniProt" id="Q3UEJ7"/>
        <DBRef source="RefSeq" id="NP_031520.1"/>
        <property name="sequence status" value="complete"/>
        <property name="property with no value"/>
```

`fake1` uses the 29-character alphabet `ABCDEFGHIJKLMNOPQRSTUVWXYZ.-*`.
`fake2` has duplicated DBRef sources and three properties with the same
name:

```xml
        <DBRef source="someDB" id="G001"/>
        <DBRef source="someDB" id="G002"/>
        <property name="test" value="1"/>
        <property name="test" value="2"/>
        <property name="test" value="3"/>
```

The last entry overrides the root source with its own attribute:

```xml
    <entry id="UniprotProtein" source="Uniprot">
        <species name="Homo sapiens" ncbiTaxID="9606"/>
        <description>Local source definition</description>
        <AAseq>PPPWAKKVFIEDVIIAGSKEFVEEFIWPAVQSE</AAseq>
    </entry>
```

`rna_example.xml` has five entries using `<RNAseq>`. The first,
`gga-let-7a-1`, is a 90-base RNA sequence with `U` bases and species
`Gallus gallus` (taxid 9031). `fake2` contains non-ASCII UTF-8 text in the
description:

```xml
    <entry id="fake2">
        <species name="Homo sapiens" ncbiTaxID="9606"/>
        <description>åÅüöÖßøä¢£$€香肠</description>
        <RNAseq>GGAGAU</RNAseq>
    </entry>
```

The final entry has an `id` containing a space, an empty description
element, no species and a 48-base sequence:

```xml
    <entry id="empty description">
    	<description></description>
        <RNAseq>UGUGGGAUGAGGUAGUAGGUUGUAUAGUUUUAGGGUCAUACCCGCAAC</RNAseq>
    </entry>
```

Every entry in all three files has exactly one sequence element, and each
file has a `minimal` entry with only the sequence (`G`, `S` and `U`
respectively).

### Things a reader must cope with

- **Record element is `<entry>`, not `<seqinfo>`.** The intro above mentions
  `<seqinfo>`; no element by that name occurs in these three files. The
  record wrapper is `<entry>`, and metadata is carried by `<species>`,
  `<description>`, `<DBRef>` and `<property>` children.
- **Version and schema URL.** `dna_example.xml` and `protein_example.xml`
  are SeqXML 0.4; `rna_example.xml` is 0.3. The `seqXMLversion` attribute
  and the version in `xsi:noNamespaceSchemaLocation` must match, and a
  reader should accept both versions.
- **Un-namespaced elements.** The elements are in no namespace, while the
  root has an `xsi` attribute. Namespace-aware parsers see local names
  with an empty namespace, not a default SeqXML namespace.
- **Optional metadata.** `minimal` entries have no species or description;
  the `empty description` entry has no species and an empty description.
  When `<species>` is present, both `name` and `ncbiTaxID` attributes are
  required; the taxid is an integer string.
- **Escaping, UTF-8 and multi-line text.** Descriptions can contain XML
  entities (`&lt;tag&gt; &quot;quoted string&quot;`), non-ASCII UTF-8
  (`åÅüöÖßøä¢£$€香肠`) and embedded newlines. Parse as XML/UTF-8 rather
  than splitting lines by hand.
- **Unusual sequence characters.** The `fake1` entries deliberately use
  full IUPAC ambiguity alphabets and gap/stop symbols: `ACGTMRWSYKVHDBXN.-`
  for DNA, `ACGUMRWSYKVHDBXN.-` for RNA and `ABCDEFGHIJKLMNOPQRSTUVWXYZ.-*`
  for protein. Do not reject them.
- **Repeated metadata and source overrides.** `fake2` in the protein file
  has two DBRefs from the same source and three properties with the same
  name; `property` may lack a `value` attribute. An entry's `source`
  attribute (`Uniprot`) overrides the root `source` (`Ensembl`).
- **Long single-line sequences.** The 2460-base sequence and others are on
  one line; line-oriented FASTA-style readers need to read element text,
  not fixed-width lines.

## Sources

- [SeqXML](https://www.seqxml.org/) and its schemas
  [0.4](http://www.seqxml.org/0.4/seqxml.xsd) and
  [0.3](http://www.seqxml.org/0.3/seqxml.xsd): element and attribute
  definitions.
- [Schmitt, Messina, Schreiber & Sonnhammer (2011), Letter to the editor:
  SeqXML and OrthoXML: standards for sequence and orthology information,
  Brief. Bioinform. 12:485-488](https://pubmed.ncbi.nlm.nih.gov/21666252/):
  the SeqXML description paper.
- [Biopython `Bio.SeqIO.SeqXmlIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.SeqXmlIO.html)
  and [source](https://github.com/biopython/biopython/blob/master/Bio/SeqIO/SeqXmlIO.py):
  SAX-based reading, the version/schema consistency check and the
  supported entry elements.
