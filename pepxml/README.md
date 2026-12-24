# pepXML

pepXML (Seattle Proteome Center/ISB, 2005) was the first widely adopted peptide
search-result XML — the TPP pipeline's native format, produced by SEQUEST, Comet,
X!Tandem and MSFragger converters.

**Files here (3):**

```text
README.md                                                         6.4 KB
mascot.pepxml                                                    33.4 KB
msfragger.pepxml                                                 95.0 KB
```

**Where they come from:** Peptide-spectrum-match examples from [HUPO-PSI mzIdentML legacy pepXML](https://github.com/HUPO-PSI/mzIdentML) and [Noble-Lab/crema](https://github.com/Noble-Lab/crema).

**Reference files:** Legacy spec: [TPP pepXML schema](https://sashimi.sourceforge.net/schema_revision/pepXML/).

## The format, from search settings to hits

Both files are in the pepXML namespace
`http://regis-web.systemsbiology.net/pepXML`. The outer element is
`<msms_pipeline_analysis>` with a date and the path of the summary XML, and
each run is a `<msms_run_summary>`:

```xml
<msms_pipeline_analysis xmlns="http://regis-web.systemsbiology.net/pepXML"
  date="2009-09-29T17:57:37Z" summary_xml="Mascot_mzml_example.xml">
<msms_run_summary base_name="" raw_data_type="" raw_data="">
<sample_enzyme name="Trypsin" description="" fidelity="specific" independent="0">
<specificity sense="C" min_spacing="1" cut="KR" no_cut="P"/>
</sample_enzyme>
<search_summary base_name="..." search_engine="MASCOT"
  precursor_mass_type="monoisotopic" fragment_mass_type="monoisotopic"
  out_data_type="" out_data="" search_id="1">
```

The search settings are inside `<search_summary>`: a `search_database`
element with the database name and size, an `enzymatic_search_constraint`
(for example `max_num_internal_cleavages="1"` and `min_number_termini="2"`),
`aminoacid_modification` entries, and a long list of `<parameter name=...>`.
In `mascot.pepxml`, two variable modifications are `Q` with `massdiff="-17.0265"`
(Gln to pyro-Glu, N-term Q) and `E` with `massdiff="-18.0106"`.

`msfragger.pepxml` has the same skeleton but different values: the run says
`raw_data_type="mzML"` and `comment="This pepXML was from calibrated spectra."`,
and the summary records `search_engine="X! Tandem"` and
`search_engine_version="MSFragger-3.5"`. Its parameters include
`decoy_prefix="rev_"`, `precursor_mass_lower="-20.0"`,
`precursor_mass_upper="20.0"`, and a terminal modification with
`massdiff="42.010601"`.

**One spectrum query.** A result is a `<spectrum_query>` with the spectrum
identifier, precursor mass, assumed charge and index. `mascot.pepxml` has
34 queries, 23 of which have a `<search_hit>`, and 11 self-closing queries
with no hit:

```xml
<spectrum_query spectrum="controllerType=0 controllerNumber=1 scan=33"
    start_scan="0" end_scan="0" precursor_neutral_mass="1673.228172"
    assumed_charge="3" index="1">
<search_result search_id="1">
<search_hit hit_rank="1" peptide="QLYENKPRRPYIL" peptide_prev_aa="-"
  peptide_next_aa="-" protein="Neurotensin" num_tot_proteins="1"
  num_matched_ions="6" calc_neutral_pep_mass="1671.909637"
  massdiff="+1.3185" num_missed_cleavages="1" is_rejected="0" ...>
<modification_info mod_nterm_mass="-16.018724"></modification_info>
<search_score name="ionscore" value="15.71"/>
<search_score name="identityscore" value="13"/>
<search_score name="expect" value="0.027"/>
</search_hit>
</search_result>
</spectrum_query>
```

The attributes are wrapped here for reading. The same fields appear in
`msfragger.pepxml` with extra attributes such as `spectrumNativeID`,
`uncalibrated_precursor_neutral_mass` and `retention_time_sec`, and with
MSFragger scores:

```xml
<spectrum_query start_scan="2" uncalibrated_precursor_neutral_mass="702.39307"
  assumed_charge="2" spectrum="134_2018_ZBS6_Ecoli_SP3_2.2.2.2"
  spectrumNativeID="controllerType=0 controllerNumber=1 scan=2" end_scan="2"
  index="1" precursor_neutral_mass="702.391"
  retention_time_sec="0.4948069900274277">
<search_result>
<search_hit peptide="LEGLSGK" massdiff="-1.8310546875E-4"
  calc_neutral_pep_mass="702.3912" ... hit_rank="1"
  num_matched_ions="4" protein="rev_tr|Q8XCR4|Q8XCR4_ECO57"
  peptide_prev_aa="K" is_rejected="0">
<search_score name="hyperscore" value="8.908"/>
<search_score name="nextscore" value="8.649"/>
<search_score name="expect" value="1.406048e+00"/>
</search_hit>
</search_result>
</spectrum_query>
```

`msfragger.pepxml` has 99 queries and 99 hits. Modified hits put a
`modified_peptide` attribute on `<modification_info>` and add child
`<mod_aminoacid_mass mass="160.030655" position="5"/>` elements inside it.

The two files also differ in their XML declarations and schema locations:
`mascot.pepxml` points at a local `pepXML_v18.xsd`, while
`msfragger.pepxml` points at `pepXML_v122.xsd` and includes an
`<?xml-stylesheet?>` instruction.

### Things a reader must cope with

- **Missing hits are still queries.** In `mascot.pepxml`, 11 of the 34
  `spectrum_query` elements are empty and self-closing. A parser that only
  looks at elements that contain `<search_result>` will lose those spectra.
- **Engine-specific scores and attributes.** `search_score` names differ by
  search engine (`ionscore`, `identityscore`, `expect` in Mascot;
  `hyperscore`, `nextscore`, `expect` in MSFragger). Do not assume a fixed
  score set or a fixed attribute list on `search_hit`.
- **Optional `search_id` and modification shape.** Mascot's `search_result`
  carries `search_id="1"`; MSFragger's `<search_result>` here has no such
  attribute. `<modification_info>` can be an empty element with only
  `mod_nterm_mass` or can contain `mod_aminoacid_mass` children.
- **Schema versions and namespaces.** Both files use the pepXML namespace,
  but different schema revisions (v18 versus v122) and different attribute
  sets. `peptide_prev_aa` and `peptide_next_aa` use `-` for a terminus.
- **Wrapped and long attributes.** Real lines, especially `protein_descr`
  and `search_summary` parameters, are much longer than the excerpts above;
  attributes may appear in any order.

## Sources

- [TPP Sashimi project on SourceForge](https://sourceforge.net/projects/sashimi/):
  the Seattle Proteome Center pipeline and legacy pepXML/protXML formats.
- [HUPO-PSI mzIdentML](https://github.com/HUPO-PSI/mzIdentML): legacy
  pepXML examples used here.
- [Noble-Lab/crema](https://github.com/Noble-Lab/crema): source of the
  MSFragger pepXML example and its calibrated-spectra workflow.
- [ProteoWizard pwiz](https://github.com/ProteoWizard/pwiz): `msconvert` and
  the wider XML MS format ecosystem.
