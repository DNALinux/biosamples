# protXML

.prot.xml files store ProteinProphet's protein-level inference — groups,
subgroups, proteins, probabilities — complementing pepXML (both from the TPP,
Nesvizhskii & Aebersold 2005).

**Files here (1):**

```text
example.prot.xml                                                 82.2 KB
```

**Where they come from:** `example.prot.xml` from [ProteoWizard example_data](https://github.com/ProteoWizard/pwiz/tree/master/example_data) (originally a TPP output).

**Reference files:** Legacy spec: [TPP protXML schema](https://sashimi.sourceforge.net/schema_revision/protXML/).

## The format, protein groups and peptides

`example.prot.xml` is in the protXML namespace
`http://regis-web.systemsbiology.net/protXML` with schema `protXML_v6.xsd`.
The root element has `summary_xml`, and the header records the search
database, organism, input counts and thresholds:

```xml
<protein_summary xmlns="http://regis-web.systemsbiology.net/protXML" ...>
<protein_summary_header reference_database="c:/Inetpub/wwwroot/dbase/ipi.HUMAN.fasta.v2.31"
  residue_substitution_list="I -> L" organism="Homo_sapiens"
  source_files="C:/Inetpub/wwwroot/ISB/data/raft/example.pep.xml"
  min_peptide_probability="0.20" min_peptide_weight="0.50"
  num_predicted_correct_prots="20.2" num_input_2_spectra="27"
  num_input_3_spectra="42" sample_enzyme="trypsin">
<program_details analysis="proteinprophet" time="2012-06-08T12:29:41"
  version=" Insilicos_LabKey_C++ (TPP v4.5 RAPTURE rev 1, ...)">
```

Inside `<proteinprophet_details>` are NSP bin statistics
(`<nsp_information>` with `nsp_distribution` rows for bins 0 to 7), a set of
`<protein_summary_data_filter>` rows at probabilities from 0.00 to 1.00, and
optional `<analysis_summary>` blocks for `asapratio`, `asapratio_pvalue` and
`xpress`.

**Protein groups.** The data section is a list of `<protein_group>`
elements, each with `group_number` and `probability`. This file has 39
groups. Group 1 begins:

```xml
<protein_group group_number="1" probability="1.0000">
<protein protein_name="IPI00003918" n_indistinguishable_proteins="2"
  probability="1.0000" percent_coverage="5.4"
  unique_stripped_peptides="YAICSALAASALPALVMSK"
  group_sibling_id="a" total_number_peptides="5"
  pct_spectrum_ids="9.22" confidence="1.00">
<parameter name="prot_length" value="427"/>
<annotation protein_description="60S ribosomal protein L4" ipi_name="IPI00003918"
  refseq_name="NP_000959" swissprot_name="P36578"
  ensembl_name="ENSP00000311430"/>
<indistinguishable_protein protein_name="IPI00102427">
  <annotation protein_description="similar to ribosomal protein L4"
    ipi_name="IPI00102427" refseq_name="XP_034640" .../>
</indistinguishable_protein>
```

A protein carries `<analysis_result>` blocks with quantitation (for example
`ASAPRatio` and `ASAPRatio_pvalue`), then `<peptide>` evidence:

```xml
<peptide peptide_sequence="YAICSALAASALPALVMSK" charge="2"
  initial_probability="0.9990" nsp_adjusted_probability="0.9999"
  peptide_group_designator="a" weight="1.00"
  is_nondegenerate_evidence="Y" n_enzymatic_termini="2"
  n_instances="2" calc_neutral_pep_mass="2322.4919">
<modification_info modified_peptide="YAICSALAASALPALVMSK">
<mod_aminoacid_mass position="4" mass="545.338806"/>
</modification_info>
</peptide>
```

The file has 54 `<peptide>` rows and 39 `<protein>` rows (one per group in
this export). The same sequence appears with charge 2 and 3 and with
different `peptide_group_designator` values `a` and `b`; another variant
uses `modified_peptide="YAIC[553]SALAASALPALVMSK"` with
`<mod_aminoacid_mass position="4" mass="553.338806"/>`. The `group_sibling_id`
and designator letters link peptides assigned to the same group.

### Things a reader must cope with

- **Nested inference layers.** The file contains protein groups, proteins,
  indistinguishable proteins, annotations, peptides, modifications and
  quantitation results in one tree. Group probability, protein probability,
  peptide `initial_probability` and `nsp_adjusted_probability` are different
  numbers and should not be substituted for one another.
- **Optional analysis blocks.** The `asapratio`, `asapratio_pvalue` and
  `xpress` elements depend on how ProteinProphet was run. Ignore
  `analysis_result` rows when only peptide evidence is needed.
- **Multiple mods and peptide variants.** The same peptide sequence appears
  several times with different charges, group designators and modification
  masses. The bracketed number in `modified_peptide` (`YAIC[553]...`) is a
  residue mass notation, not a sequence character.
- **Legacy paths and metadata.** `reference_database`, `source_files` and
  `summary_xml` contain Windows paths from the original TPP run. The schema
  is protXML v6 and the root uses a default namespace.
- **Counts from the header.** `num_input_2_spectra="27"` and
  `num_input_3_spectra="42"` describe input spectra, while
  `num_predicted_correct_prots="20.2"` is a model estimate, not a count of
  `<protein>` elements.

## Sources

- [TPP Sashimi project on SourceForge](https://sourceforge.net/projects/sashimi/):
  the Trans-Proteomic Pipeline and the legacy protXML schema.
- [ProteoWizard example data](https://github.com/ProteoWizard/pwiz/tree/master/example_data):
  source of `example.prot.xml`, originally a TPP output.
- [ProteoWizard pwiz](https://github.com/ProteoWizard/pwiz): the example
  data collection and XML conversion tools.
