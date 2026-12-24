# E-utilities XML

NCBI's Entrez Programming Utilities return structured XML records (einfo database
summaries, elink neighbour lists, efetch full records, biosample metadata) — the programmatic
interface to PubMed, PubMed Central, GenBank, BioSample and friends. Consumed by
Bio.Entrez, entrezpy and the RNCBI reticulate tools.

**Files here (5):**

```text
README.md                                                         7.5 KB
biosample.xml                                                     3.4 KB
efetch_pmc.xml                                                    3.8 KB
einfo1.xml                                                        1.2 KB
elink1.xml                                                       11.0 KB
```

**Where they come from:** `einfo1.xml`, `elink1.xml`, `efetch_pmc.xml`, `biosample.xml` from [Biopython Tests/Entrez](https://github.com/biopython/biopython/tree/master/Tests/Entrez).

**Reference files:** Spec: the [E-utilities Quick Start](https://www.ncbi.nlm.nih.gov/books/NBK25499/).

## The format, one response per utility

These files are not one format with one schema. Each E-utilities call has its own
root element, DTD and element vocabulary:

| File | Response | Root element | DOCTYPE |
|---|---|---|---|
| `einfo1.xml` | `einfo` database list | `eInfoResult` | `einfo 20190110` |
| `elink1.xml` | `elink` linked IDs | `eLinkResult` | `elink 20101123` |
| `efetch_pmc.xml` | `efetch` for a PMC article | `pmc-articleset` | `ARTICLE SET 2.0` |
| `biosample.xml` | BioSample record | `BioSampleSet` | none |

`einfo1.xml` declares the einfo DTD and wraps a `DbList` of `DbName` elements.
The file lists 39 databases, starting with `pubmed`, `protein`, `nuccore` and
ending with `gtr`:

```xml
<?xml version="1.0" encoding="UTF-8" ?>
<!DOCTYPE eInfoResult PUBLIC "-//NLM//DTD einfo 20190110//EN" "https://eutils.ncbi.nlm.nih.gov/eutils/dtd/20190110/einfo.dtd">
<eInfoResult>
<DbList>

	<DbName>pubmed</DbName>
	<DbName>protein</DbName>
	<DbName>nuccore</DbName>
	<DbName>ipg</DbName>
	<DbName>nucleotide</DbName>
```

`elink1.xml` starts with a `LinkSet` that names the source database, the query
IDs and one or more `LinkSetDb` blocks. Every `LinkSetDb` here has
`<DbTo>pubmed</DbTo>` but a different `LinkName`:

```xml
<eLinkResult>

  <LinkSet>
    <DbFrom>pubmed</DbFrom>
    <IdList>
      <Id>9298984</Id>
    </IdList>
    <LinkSetDb>
      <DbTo>pubmed</DbTo>
      <LinkName>pubmed_pubmed</LinkName>
      
        <Link>
				<Id>9298984</Id>
			</Link>
        <Link>
				<Id>8794856</Id>
			</Link>
```

The query is PMID `9298984`. The seven `LinkName` blocks and their link counts are:

| `LinkName` | Links |
|---|---|
| `pubmed_pubmed` | 101 |
| `pubmed_pubmed_citedin` | 39 |
| `pubmed_pubmed_combined` | 5 |
| `pubmed_pubmed_five` | 5 |
| `pubmed_pubmed_refs` | 56 |
| `pubmed_pubmed_reviews` | 1 |
| `pubmed_pubmed_reviews_five` | 5 |

There are 212 `Link` elements in total. The first linked ID is the query itself.

`biosample.xml` is a BioSample record for `SAMN03502652` (internal ID `3502652`).
The whole file is a single line with long runs of spaces between elements. This
is the start of that line:

```text
<?xml version="1.0" ?>
<BioSampleSet><BioSample access="controlled-access" publication_date="2015-04-23T01:25:03.980" last_update="2019-07-03T19:34:04.987" submission_date="2015-04-23T01:25:03.980" id="3502652" accession="SAMN03502652">   <Ids>     <Id db="BioSample" is_primary="1">SAMN03502652</Id>     <Id db="dbGaP" db_label="
```

It has two `Id` elements (`BioSample` primary and a hidden `dbGaP` ID), a
`Description`, an `Owner`, a `Package` and 18 `Attribute` elements. An attribute
carries three name forms, for example:

```xml
<Attribute attribute_name="sex" harmonized_name="sex" display_name="sex">female</Attribute>
```

The record ends with `<Status status="live" when="2019-07-03T19:07:34"/>` inside
`<BioSample>` and then `</BioSampleSet>`.

`efetch_pmc.xml` is a PMC article set in JATS/PMC XML. It declares the
NLM article-set DTD, uses the MathML and XLink namespaces on `<article>`, and has
an `article-type="correction"` attribute. The article is an author correction
with four `article-id` values (`pmid` 34527728, `pmc` 8435807, `doi`
10.1183/23120541.50193-2021 and `publisher-id` 50193-2021):

```xml
<?xml version="1.0" ?>
<!DOCTYPE pmc-articleset PUBLIC "-//NLM//DTD ARTICLE SET 2.0//EN" "https://dtd.nlm.nih.gov/ncbi/pmc/articleset/nlm-articleset-2.0.dtd">
<pmc-articleset><article xmlns:mml="http://www.w3.org/1998/Math/MathML" xmlns:xlink="http://www.w3.org/1999/xlink" article-type="correction" dtd-version="1.3">
  <?properties open_access?>
  <processing-meta base-tagset="archiving" mathml-version="3.0" table-model="xhtml" tagset-family="jats">
    <restricted-by>pmc</restricted-by>
  </processing-meta>
  <front>
    <journal-meta>
      <journal-id journal-id-type="nlm-ta">ERJ Open Res</journal-id>
```

The front matter has `journal-meta`, `article-meta`, publication dates, a
licence block, and a `related-article` element pointing at the corrected article.
The body holds one paragraph about a corrected confidence limit. The file has no
trailing newline.

### Things a reader must cope with

- **Do not write one parser for all four files.** Check the root element and
  select the matching schema: einfo, elink, PMC article set or BioSample set.
  `biosample.xml` has no `DOCTYPE`, while the other three do, and the PMC file
  uses XML namespaces (`mml`, `xlink`, and an inline `ali` namespace) that are
  absent from the Entrez files.
- **`elink` returns several link sets for one query.** All seven `LinkSetDb`
  blocks here have the same `<DbTo>pubmed</DbTo>` and the same query ID; only
  `LinkName` separates them. Selecting the first `LinkSetDb` gives `pubmed_pubmed`
  links, not every link. The `<Link>` elements also contain tabs and newlines
  around `<Id>`, so strip whitespace after XML parsing.
- **BioSample is compact and has repeated attribute keys.** The file is one line
  with padding spaces, not nested indentation. `harmonized_name="molecular_data_type"`
  occurs twice (`SNP Genotypes (Array)` and `SNP Genotypes (imputed)`), so a map
  keyed by `harmonized_name` loses one value. The display name can differ from
  the submitted name (`attribute_name="body site"` with `harmonized_name="tissue"`).
  The `access` attribute is `controlled-access`, and the hidden `dbGaP` ID has
  `is_hidden="1"`.
- **PMC XML is JATS plus PMC processing elements.** Expect a processing
  instruction (`<?properties open_access?>`), numeric character references such
  as `&#x201C;`, `&#x2212;` and `&#xA9;`, nested inline tags inside `<title>`,
  and external DTD and namespace URLs. Use an XML parser that expands character
  references.
- **E-utilities output can change content without changing the DTD name.** The
  database list in `einfo1.xml` contains both old and current database names
  (`nucleotide` beside `nuccore`) and is ordered by NCBI, not alphabetically.
  Do not hard-code the list from this file.
- **No XML namespaces in einfo/elink/biosample.** Those three have unprefixed
  elements; only the PMC article declares namespaces. A parser that assumes a
  default namespace will fail on the Entrez responses.

## Sources

- [E-utilities Quick Start](https://www.ncbi.nlm.nih.gov/books/NBK25499/): the
  E-utilities endpoints and response formats.
- [Entrez Programming Utilities Help](https://www.ncbi.nlm.nih.gov/books/NBK25497/):
  the full E-utilities documentation, including einfo, elink and efetch.
- [Biopython Tests/Entrez](https://github.com/biopython/biopython/tree/master/Tests/Entrez):
  the directory containing these four XML files.
