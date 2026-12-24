# KEGG records & KGML

KEGG flat-file entries (compound, enzyme, gene, reaction) mirror the KEGG REST
records of the Kyoto Encyclopedia of Genes and Genomes (Kanehisa & Goto, 2000); KGML is
KEGG's XML markup of metabolic pathway graphs. Consumed by BioPython (Bio.KEGG), pathview,
iPath and Reactome-style renderers.

**Files here (4):**

```text
README.md                                                         8.2 KB
compound.sample                                                  16.0 KB
enzyme.new                                                        3.8 KB
ko00010.xml                                                      66.3 KB
```

**Where they come from:** `compound.sample`, `enzyme.new`, `ko00010.xml` (a KGML) from [Biopython Tests/KEGG](https://github.com/biopython/biopython/tree/master/Tests/KEGG).

**Reference files:** `ko00010.xml` is a KGML: [KGML description](https://www.genome.jp/kegg/xml/docs/).

## The format, entry by entry

Two syntaxes live in this folder: KEGG flat-file records (`compound.sample`,
`enzyme.new`) and KGML pathway XML (`ko00010.xml`).

### Flat-file records

A flat-file record is a series of `FIELD` lines. The field name starts in column 1
and is padded to 12 characters, so the value starts in column 13. Continuation
lines begin with 12 spaces. A record ends with `///`. `compound.sample` is a
multi-record file with eight entries (`C00023`, `C00017`, `C00099`, `C00294`,
`C00298`, `C00348`, `C00349` and `C01386`); there is no blank line between the
`///` line and the next `ENTRY`:

```text
ENTRY       C00023                      Compound
NAME        Iron
FORMULA     Fe
EXACT_MASS  55.9349
MOL_WEIGHT  55.845
COMMENT     Iron and iron compounds
            Usually existing as +2 or +3 cations
            Iron(2+) [CPD:C14818]
            Iron(3+) [CPD:C14819]
            Iron-sulfur [CPD:C00824]
            Heme [CPD:C00032]
BRITE       Risk category of Japanese OTC drugs [BR:br08312]
             Second-class OTC drugs
              Crude drugs
               Iron powder
                C00023  Iron
DBLINKS     CAS: 7439-89-6
            PubChem: 3325
            ChEBI: 18248
            NIKKAJI: J95.171D
ATOM        1
            1   Z   Fe   22.1200  -16.1700
BOND        0
///
```

The fields seen in the compound file include `ENTRY` (ID and the word `Compound`,
separated by spaces), `NAME` (names separated by `;`, with continuation lines for
longer lists), `FORMULA`, `EXACT_MASS`, `MOL_WEIGHT`, `COMMENT`, `REACTION` (reaction
IDs), `PATHWAY` (map ID and title), `ENZYME` (EC numbers), `MODULE`, `BRITE`
(hierarchy), `DBLINKS` (database and identifier), `REMARK`, `ATOM`, `BOND` and, in
`C00017`, `BRACKET`, `ORIGINAL` and `REPEAT`. `ATOM` and `BOND` lines start with a
count, then one line per atom or bond:

```text
ATOM        11
            1   N1a N    23.5200  -21.2800
            2   C1c C    24.7100  -20.5800
...
BOND        10
            1     1   2 1
            2     2   3 1
            3     3   4 1
            4     3   5 2
...
            10    2  11 1 #Up
```

`enzyme.new` holds one enzyme entry, EC `6.2.1.25`:

```text
ENTRY       EC 6.2.1.25                 Enzyme
NAME        benzoate---CoA ligase;
            benzoate---coenzyme A ligase;
            benzoyl-coenzyme A synthetase;
            benzoyl CoA synthetase (AMP forming)
CLASS       Ligases;
            Forming carbon-sulfur bonds;
            Acid-thiol ligases
SYSNAME     benzoate:CoA ligase (AMP-forming)
REACTION    ATP + benzoate + CoA = AMP + diphosphate + benzoyl-CoA [RN:R01422]
ALL_REAC    R01422
SUBSTRATE   ATP [CPD:C00002];
            benzoate [CPD:C00180];
            CoA [CPD:C00010]
PRODUCT     AMP [CPD:C00020];
            diphosphate [CPD:C00013];
            benzoyl-CoA [CPD:C00512]
```

This entry also has `COMMENT`, `HISTORY`, two `REFERENCE` blocks (the second has
`[PMID:2857161]`), `PATHWAY`, `ORTHOLOGY`, a long `GENES` block with organism
prefixes such as `RPJ: N234_07060`, and `DBLINKS`.

### KGML pathway XML

`ko00010.xml` is KGML version 0.7.2 for the reference glycolysis/gluconeogenesis
map. Its DTD is an HTTP URL in the DOCTYPE, and the file has no default XML
namespace. The root `pathway` carries the map ID, organism code `ko`, title and
image/link URLs:

```xml
<?xml version="1.0"?>
<!DOCTYPE pathway SYSTEM "http://www.kegg.jp/kegg/xml/KGML_v0.7.2_.dtd">
<!-- Creation date: Sep 21, 2016 14:03:10 +0900 (GMT+9) -->
<pathway name="path:ko00010" org="ko" number="00010"
         title="Glycolysis / Gluconeogenesis"
         image="http://www.kegg.jp/kegg/pathway/ko/ko00010.png"
         link="http://www.kegg.jp/kegg-bin/show_pathway?ko00010">
    <entry id="13" name="ko:K01623 ko:K01624 ko:K01622 ko:K11645 ko:K16305 ko:K16306" type="ortholog" reaction="rn:R01070"
        link="http://www.kegg.jp/dbget-bin/www_bget?K01623+K01624+K01622+K11645+K16305+K16306">
        <graphics name="K01623..." fgcolor="#000000" bgcolor="#BFBFFF"
             type="rectangle" x="483" y="407" width="46" height="17"/>
    </entry>
```

There are 99 `entry` elements: 61 are `type="ortholog"`, 31 `type="compound"` and
7 `type="map"`. An entry's `id` is a path-local string (the highest ID in this
file is `145`, so IDs are sparse). An ortholog entry can list several KO IDs in
`name`, and its `graphics` child gives the rectangle or other shape, colours and
coordinates. Compound entries use `name="cpd:C00033"` with a circle shape, and map
entries use `name="path:ko00030"` with a round rectangle.

The map also has 244 `relation` elements and 61 `reaction` elements. A relation
links two entry IDs and carries a subtype; all 244 subtypes in this file are
`compound`:

```xml
    <relation entry1="70" entry2="72" type="ECrel">
        <subtype name="compound" value="85"/>
    </relation>
```

A reaction has an ID that is also an entry ID, a reaction name and a direction
type. Its substrate and product `id` attributes refer to entry IDs, while the
`name` attributes use compound IDs:

```xml
    <reaction id="37" name="rn:R00710" type="reversible">
        <substrate id="100" name="cpd:C00084"/>
        <product id="40" name="cpd:C00033"/>
    </reaction>
```

All 128 substrate/product references and all 61 reaction IDs in this file exist
among the 99 entry IDs.

### Things a reader must cope with

- **The flat-file layout is column-based.** Field names occupy columns 1 to 11 and
  the value starts at column 13; continuation lines leave the first 12 columns
  blank. Values may contain trailing spaces (the `REACTION` and `ENZYME` lines in
  `compound.sample` do), and `NAME` continuation lines end with `;`. Do not parse
  by collapsing whitespace unless the field grammar permits it.
- **A flat file can hold many records.** `compound.sample` has eight entries
  separated by `///`, while `enzyme.new` has one. Always loop on `ENTRY` and
  `///`; do not assume one record per file.
- **KGML IDs are references, not element order.** Entry IDs are sparse strings
  (`13`, `37`, `38`, ..., up to `145`), and relation, reaction, substrate and
  product attributes point back to those IDs. A renderer must build the entry map
  before resolving relations and reactions.
- **The `graphics name` is often truncated.** An ortholog entry can have
  `name="ko:K01623 ko:K01624 ..."` while its `graphics` element shows
  `name="K01623..."`. Use the entry `name` for the full list and the graphics
  values only for drawing.
- **This KGML is a 2016 snapshot.** Its comment gives `Sep 21, 2016`, and the DTD
  is version 0.7.2. It is not a live KEGG record; IDs, coordinates and relations
  should be checked against the current KEGG API when current data is needed.
- **The DTD is external and HTTP.** A standalone XML parser that resolves
  external DTDs may try to fetch `http://www.kegg.jp/kegg/xml/KGML_v0.7.2_.dtd`.
  The document itself has no namespace, so namespace-unaware parsers work.

## Sources

- [KGML Document](https://www.genome.jp/kegg/xml/docs/): the KGML specification,
  including `entry`, `relation` and `reaction` elements.
- [KEGG API](https://www.kegg.jp/kegg/rest/keggapi.html): KEGG REST endpoints and
  flat-file record retrieval.
- [KEGG](https://www.genome.jp/kegg/kegg1.html): KEGG overview and database
  documentation.
- [Biopython Tests/KEGG](https://github.com/biopython/biopython/tree/master/Tests/KEGG):
  the directory containing these KEGG and KGML samples.
