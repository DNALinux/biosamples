# mzIdentML

mzIdentML (mzid, HUPO-PSI, 2011, replacing pepXML as the PSM exchange standard)
records peptide-spectrum matches, protein level inference and search settings, with
evidence provenance; consumed by Proteome Discoverer, OpenMS, MSstats, pyteomics.

**Files here (4):**

```text
55merge_omssa.mzid                                              113.2 KB
MPC_example_Multiple_search_engines.mzid                         54.6 KB
Mascot_NA_example.mzid                                           32.8 KB
README.md                                                         7.5 KB
```

**Where they come from:** `Mascot_NA_example.mzid`, `MPC_example_Multiple_search_engines.mzid`, `55merge_omssa.mzid` from [HUPO-PSI mzIdentML examples](https://github.com/HUPO-PSI/mzIdentML/tree/master/examples).

**Reference files:** Spec: [PSI mzIdentML 1.1](https://www.psidev.info/mzidentml).

## The format, from sequences to proteins

All three files use the mzIdentML 1.1 namespace
`http://psidev.info/psi/pi/mzIdentML/1.1` and version `1.1.0`. The root
element declares the schema and creation date:

```xml
<MzIdentML xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
 xsi:schemaLocation="http://psidev.info/psi/pi/mzIdentML/1.1
   https://raw.githubusercontent.com/HUPO-PSI/mzIdentML/master/schema/mzIdentML1.1.0.xsd"
 xmlns="http://psidev.info/psi/pi/mzIdentML/1.1"
 id="" version="1.1.0" creationDate="2009-08-18T18:03:05">
```

A file is a set of linked sections: `cvList` and `AnalysisSoftwareList`,
`Provider` and `AuditCollection`, `SequenceCollection`,
`AnalysisProtocolCollection`, and `DataCollection`.

**Sequences, peptides and evidence.** `SequenceCollection` holds three
record types. `DBSequence` is a database protein or translated nucleotide
entry; `Peptide` is a peptide sequence with optional modifications;
`PeptideEvidence` places a peptide inside a `DBSequence`. From
`Mascot_NA_example.mzid`:

```xml
<Peptide id="peptide_1_1">
  <PeptideSequence>CLRII</PeptideSequence>
</Peptide>
<PeptideEvidence id="PE_1_1_gi|90987750_1" start="20" end="24" pre="K"
  post="-" translationTable_ref="TT_1" frame="1" isDecoy="false"
  dBSequence_ref="DBSeq_gi|90987750" peptide_ref="peptide_1_1" />
```

The `DBSequence` entries here have nucleotide `<Seq>` strings, and the
`SearchDatabase` is marked `MS:1001079` (database type nucleotide). A
modified peptide adds a child element, as in `55merge_omssa.mzid`:

```xml
<Peptide id="VIDENFGLVEGLMTTVHAATGTQK_1@12">
  <PeptideSequence>VIDENFGLVEGLMTTVHAATGTQK</PeptideSequence>
  <Modification monoisotopicMassDelta="15.994915" location="13">
    <cvParam accession="UNIMOD:35" cvRef="UNIMOD" name="Oxidation"/>
  </Modification>
</Peptide>
```

**Search protocols and inputs.** `AnalysisProtocolCollection` contains one
`SpectrumIdentificationProtocol` per search engine and a
`ProteinDetectionProtocol` for protein inference.
`MPC_example_Multiple_search_engines.mzid` has two search protocols,
`SEQUEST_proto` and `Mascot_proto`, plus `ProteinExtractor_proto`.
`DataCollection/Inputs` names the raw source, the `SearchDatabase` and the
`SpectraData`; `AnalysisData` holds `SpectrumIdentificationList` and
`ProteinDetectionList`.

**Peptide-spectrum matches.** Each `SpectrumIdentificationResult` is one
spectrum, keyed by `spectrumID` and `spectraData_ref`. Its
`SpectrumIdentificationItem` children are ranked candidate peptides, linked
to `PeptideEvidence` by reference and scored with CV parameters (the
fragment-ion block is omitted here):

```xml
<SpectrumIdentificationResult id="SIR_1" spectrumID="query=1"
    spectraData_ref="SD_1">
  <SpectrumIdentificationItem id="SII_1_1" calculatedMassToCharge="617.380308"
      chargeState="1" experimentalMassToCharge="617.380865"
      peptide_ref="peptide_1_1" rank="1" passThreshold="true">
    <PeptideEvidenceRef peptideEvidence_ref="PE_1_1_gi|90987750_1"/>
    <cvParam accession="MS:1001171" name="mascot:score" cvRef="PSI-MS" value="45.99" />
    <cvParam accession="MS:1001172" name="mascot:expectation value"
             cvRef="PSI-MS" value="2.51767692775885e-005" />
  </SpectrumIdentificationItem>
</SpectrumIdentificationResult>
```

Here `spectrumID="query=1"` is a Mascot query number, declared by the
`SpectraData` entry as `MS:1001528` (Mascot query number) for the MGF file
`est_coding_test.mgf`. `Mascot_NA_example.mzid` also gives fragment ions in
`<Fragmentation>`: an `IonType` with index, charge and `FragmentArray`
values for `m_mz`, `m_intensity` and `m_error`.

**Protein inference.** `ProteinDetectionList` groups proteins into
`ProteinAmbiguityGroup` elements. Each `ProteinDetectionHypothesis` points
to a `DBSequence` and lists supporting `PeptideHypothesis` entries, each
referencing one or more `SpectrumIdentificationItem` IDs. In
`MPC_example_Multiple_search_engines.mzid` the group is `group1` and the
hypothesis lists peptide evidences with item references such as
`SEQ_spec1_pep1`.

The files differ in what they contain:

| File | Producer | DBSequence | Peptide | Evidence | SIR | SII | PDH |
|---|---|---|---|---|---|---|---|
| `Mascot_NA_example.mzid` | Mascot Parser 2.3.0.0 | 3 | 4 | 4 | 4 | 8 | 3 |
| `MPC_example_Multiple_search_engines.mzid` | handcrafted example | 7 | 19 | 22 | 18 | 44 | 7 |
| `55merge_omssa.mzid` | OMSSA | 66 | 69 | 71 | 39 | 99 | 0 |

SIR is `SpectrumIdentificationResult`, SII is `SpectrumIdentificationItem`
and PDH is `ProteinDetectionHypothesis`. `55merge_omssa.mzid` has an empty
`<ProteinDetectionList id="PDL_1">`
element and uses `passThreshold="false"` on some items; its OMSSA scores are
`OMSSA:evalue` (`MS:1001328`) and `OMSSA:pvalue` (`MS:1001329`).

### Things a reader must cope with

- **References, not nesting.** Peptides, evidence, spectra and protein
  hypotheses live in different sections and are joined by id attributes
  (`peptide_ref`, `dBSequence_ref`, `peptideEvidence_ref`,
  `spectrumIdentificationItem_ref`). A match cannot be read from the
  `SpectrumIdentificationResult` block alone.
- **Several candidates per spectrum.** One `SpectrumIdentificationResult`
  can contain several ranked `SpectrumIdentificationItem` entries. The
  counts above show this: Mascot has 4 results and 8 items, MPC 18 results
  and 44 items, OMSSA 39 results and 99 items.
- **Ranking and threshold flags vary.** Check `rank` and `passThreshold`
  rather than taking every item. In `55merge_omssa.mzid` the first item has
  `passThreshold="false"`, and the protein detection list is empty.
- **Scores are CV parameters.** Each engine uses its own accessions and
  names, such as `mascot:score` and `mascot:expectation value`, OMSSA
  `OMSSA:evalue` and `OMSSA:pvalue`, and ProteinScape
  `ProteinScape:SequestMetaScore`. Score semantics are not interchangeable.
- **Handcrafted example data.** `MPC_example_Multiple_search_engines.mzid`
  begins with a comment warning that masses, scores, coverage and
  `spectrumID` values are placeholders for structure only. Do not treat its
  numbers as real identifications.
- **Encodings and versions.** The files are XML 1.0 at version 1.1.0, but
  `55merge_omssa.mzid` declares encoding `Cp1252` while the other two
  declare `UTF-8`. `MPC` adds the `BTO` vocabulary and a `ProteinExtractor`
  protocol.

## Sources

- [PSI mzIdentML page](https://www.psidev.info/mzidentml): the standard and
  schema page.
- [HUPO-PSI mzIdentML repository](https://github.com/HUPO-PSI/mzIdentML) and
  its [examples directory](https://github.com/HUPO-PSI/mzIdentML/tree/master/examples):
  the three files and the 1.1.0 schema at
  `schema/mzIdentML1.1.0.xsd`.
- [PSI mass spectrometry](https://www.psidev.info/groups/mass-spectrometry):
  the controlled vocabulary behind the `PSI-MS` accessions in the files.
