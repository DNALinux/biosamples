# InterProScan

InterProScan (EMBL-EBI) annotates protein sequences with domain signatures from
Pfam, SMART, PROSITE, etc.; the XML output bundles the per-sequence hits and GO terms.

**Files here (2):**

```text
README.md                                                         7.5 KB
test_001.xml                                                     14.3 KB
```

**Where they come from:** `test_001.xml` from [Biopython Tests/InterProScan](https://github.com/biopython/biopython/tree/master/Tests/InterProScan).

**Reference files:** Format reference: the [InterProScan](https://interproscan-docs.readthedocs.io/) documentation.

## The format, protein by protein

`test_001.xml` is InterProScan 5 XML, version `5.26-65.0`, as stated on the root
element. The root uses a default namespace:

```xml
<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<protein-matches xmlns="http://www.ebi.ac.uk/interpro/resources/schemas/interproscan5" interproscan-version="5.26-65.0">
    <protein>
        <sequence md5="fd17e73db0deb5f461347ec2eda4e559">MDPMDIVGKSKEDASLPKATMTKIIKEMLPPDVRVARDAQDLLIECCVEFINLVSSESNDVCNKEDKRTIAPEHVLKALQVLGFGEYIEEVYAAYEQHKYETMDTQRSVKWNPGAQMTEEEAAAEQQRMFAEARARMNGGVSVPQPEHPETDQRSPQS</sequence>
        <xref id="AT5G23090.4" name="pacid=19665592 transcript=AT5G23090.4 locus=AT5G23090 ID=AT5G23090.4.TAIR10 annot-version=TAIR10"/>
        <matches>
```

The file has four `protein` elements. Each protein has one `sequence` with an MD5
attribute, one `xref` whose `id` is the protein identifier and whose `name`
packs key/value fields as text, and one `matches` wrapper. The third protein
(`AT3G26880.1`) has a single Pfam match; the fourth (`AT4G26850.1`) has an empty
`<matches/>`. The first two proteins carry several analysis types:

```xml
            <hmmer3-match evalue="5.7E-22" score="77.7">
                <signature ac="PF00808" desc="Histone-like transcription factor (CBF/NF-Y) and archaeal histone" name="CBFD_NFYB_HMF">
                    <entry ac="IPR003958" desc="Transcription factor CBF/NF-Y/archaeal histone domain" name="CBFA_NFYB_domain" type="DOMAIN">
                        <go-xref category="MOLECULAR_FUNCTION" db="GO" id="GO:0050660" name="flavin adenine dinucleotide binding"/>
                        <go-xref category="BIOLOGICAL_PROCESS" db="GO" id="GO:0055114" name="oxidation-reduction process"/>
                        <pathway-xref db="KEGG" id="00720+1.3.5.1" name="Carbon fixation pathways in prokaryotes"/>
                        ...
                    </entry>
                    <models>
                        <model ac="PF00808" desc="Histone-like transcription factor (CBF/NF-Y) and archaeal histone" name="CBFD_NFYB_HMF"/>
                    </models>
                    <signature-library-release library="PFAM" version="31.0"/>
                </signature>
                <locations>
                    <hmmer3-location env-end="79" env-start="14" score="76.7" evalue="1.1E-21" hmm-start="1" hmm-end="65" start="14" end="79"/>
                    <hmmer3-location env-end="89" env-start="24" score="76.7" evalue="1.1E-21" hmm-start="11" hmm-end="75" start="24" end="89"/>
                </locations>
            </hmmer3-match>
```

The match element name identifies the analysis, and each flavor has its own
location element names and attributes:

| Match element | Count | Library seen | Location element | Notes |
|---|---|---|---|---|
| `hmmer3-match` | 4 | PFAM 31.0 | `hmmer3-location` | Has `evalue`, `score`, `env-start`, `env-end`, `hmm-start`, `hmm-end`, `start`, `end` |
| `hmmer2-match` | 1 | SMART 7.1 | `hmmer2-location` | One `SMART` `SM00220` protein kinase hit |
| `superfamilyhmmer3-match` | 1 | SUPERFAMILY 1.75 | `superfamilyhmmer3-location` | Has `evalue` on the match; location has only `start` and `end` |
| `coils-match` | 1 | COILS 2.2.1 | `coils-location` | No `evalue` or `score`; location 636 to 642 |
| `mobidblite-match` | 2 | MOBIDB_LITE 1.0 | `mobidblite-location` | Disorder predictions, no `evalue` or `score`; locations 136 to 158 and 36 to 58 |

The match elements total nine across the four proteins. `go-xref` elements occur
ten times (GO IDs such as `GO:0004672` protein kinase activity and `GO:0005524` ATP
binding); `pathway-xref` elements occur 14 times, all inside the first protein.
Libraries and versions named in `signature-library-release` are PFAM 31.0, GENE3D
4.1.0, MOBIDB_LITE 1.0, SUPERFAMILY 1.75, COILS 2.2.1 and SMART 7.1.

Some signatures have no InterPro entry. For example `PF05938`
(`Self-incomp_S1`, location 25 to 131) has only a `signature` and `models`, with
no `entry`, `go-xref` or `pathway-xref`. The GENE3D match lists 38 `model`
children under `<models>`; `PF00808` lists one. The second protein's protein kinase
hits share GO terms such as `GO:0004672` and `GO:0006468` between a SMART
`hmmer2-match` and a Pfam `hmmer3-match`.

### Things a reader must cope with

- **The default XML namespace.** Every element is in
  `http://www.ebi.ac.uk/interpro/resources/schemas/interproscan5`. A parser using
  namespace-aware APIs sees names like `{http://www.ebi.ac.uk/interpro/resources/schemas/interproscan5}protein-matches`;
  namespace-unaware or locally stripped parsers see `protein-matches`. Choose one
  convention and apply it consistently.
- **The analysis name is part of the tag name.** There is no generic `match`
  element with an attribute naming the tool. A parser must handle
  `hmmer3-match`, `hmmer2-match`, `superfamilyhmmer3-match`, `coils-match` and
  `mobidblite-match` separately; their attributes and location tags differ. Coils
  and MobiDB-lite matches carry no `evalue` or `score`; `superfamilyhmmer3-match`
  carries `evalue` but no `score`.
- **One match can have several locations.** The first `hmmer3-match` in the
  excerpt has two `hmmer3-location` entries, `14` to `79` and `24` to `89`. Do not
  collapse a match to one coordinate pair, and keep the envelope (`env-start`,
  `env-end`) separate from the model and alignment coordinates (`start`, `end`,
  `hmm-start`, `hmm-end`).
- **Empty matches are valid.** The fourth protein, `AT4G26850.1`, has
  `<matches/>`; a parser should emit zero hits rather than skipping the protein.
  Its xref still identifies it.
- **Signature metadata is optional.** A `signature` may omit `desc`, and a
  signature may have no `entry` child (see `PF05938`). `entry` can carry `type`
  values such as `DOMAIN` and `HOMOLOGOUS_SUPERFAMILY`. `go-xref` and
  `pathway-xref` are children of `entry`, not of `signature`.
- **The `xref name` attribute is not a single identifier.** It is a
  space-separated string of `key=value` pairs
  (`pacid=19665592 transcript=AT5G23090.4 ...`), while `xref id` is the short
  protein ID. Split the `name` and parse the pairs when those fields are needed.
- **GO terms repeat across analyses.** The same GO IDs appear in both the SMART
  and Pfam kinase hits of `AT4G21230.1`, and GO terms can be duplicated when
  signatures overlap. Deduplicate by GO ID when a set of terms is wanted.

## Sources

- [InterProScan documentation](https://interproscan-docs.readthedocs.io/): user
  documentation for InterProScan 5, including XML output formats.
- [InterProScan output formats wiki](https://github.com/ebi-pf-team/interproscan/wiki/OutputFormats):
  descriptions of the supported output formats and their elements.
- [InterProScan 5 XML schema](https://www.ebi.ac.uk/interpro/resources/schemas/interproscan5):
  the schema namespace declared by `test_001.xml`.
- [Biopython Tests/InterProScan](https://github.com/biopython/biopython/tree/master/Tests/InterProScan):
  the directory containing `test_001.xml`.
