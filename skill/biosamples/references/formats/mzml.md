# mzML

mzML (HUPO-PSI Proteomics Standards Initiative, 2009, replacing mzXML and
netCDF) is the XML exchange format for LC-MS(/MS): spectra encoded as binary
base-64 arrays with CV-controlled metadata (instrument, MS levels, precursor windows).
Standard input of msconvert (ProteoWizard), OpenMS, DIA-NN, Skyline, maxquant, pyteomics.

**Files here (4):**

```text
README.md                                                         7.6 KB
small.pwiz.1.1.mzML                                              4.87 MB
testdata.mzml                                                    80.3 KB
tiny.pwiz.1.1.mzML                                               24.5 KB
```

**Where they come from:** `small.pwiz.1.1.mzML`, `tiny.pwiz.1.1.mzML` from [ProteoWizard example data](https://github.com/ProteoWizard/pwiz/tree/master); `testdata.mzml` from [matchms test spectra](https://github.com/matchms/matchms/tree/master/tests/testdata).

**Reference files:** Spec: [HUPO-PSI mzML 1.1.0](https://www.psidev.info/mzml) schema page.

## The format, element by element

All three files use the mzML namespace `http://psi.hupo.org/ms/mzml` and are
wrapped in the indexed form, `<indexedmzML>`, from the PSI indexed schema:

```xml
<?xml version="1.0" encoding="ISO-8859-1"?>
<indexedmzML xmlns="http://psi.hupo.org/ms/mzml"
  xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
  xsi:schemaLocation="http://psi.hupo.org/ms/mzml
    http://psidev.info/files/ms/mzML/xsd/mzML1.1.0_idx.xsd">
  <mzML ... id="urn:lsid:psidev.info:mzML.instanceDocuments.tiny.pwiz"
        version="1.1.0">
```

The wrapper adds an `<indexList>` at the end with byte offsets of each
spectrum and a `<fileChecksum>`. The mzML body itself is metadata followed by
a `<run>` containing a `<spectrumList>`.

**Vocabulary and metadata.** `<cvList>` declares the ontologies used by the
file. `tiny.pwiz.1.1.mzML` names the PSI-MS ontology (version 2.26.0) and the
Unit Ontology; `testdata.mzml` names PSI-MS 3.65.0 and UO 12:10:2011. Every
metadata value is a `<cvParam>` with `cvRef`, `accession`, `name` and
`value`, and often a unit:

```xml
<cvParam cvRef="MS" accession="MS:1000016" name="scan start time"
         value="5.8905000000000003" unitCvRef="UO"
         unitAccession="UO:0000031" unitName="minute"/>
```

`tiny.pwiz.1.1.mzML` also uses `<referenceableParamGroupList>`. A spectrum
then says `<referenceableParamGroupRef ref="CommonMS1SpectrumParams"/>`,
whose definition carries `MS:1000579` (MS1 spectrum) and `MS:1000130`
(positive scan). A reader has to expand these references before using the
spectrum parameters.

**One spectrum.** This is the start of the first spectrum in
`tiny.pwiz.1.1.mzML`, with some attributes and lines trimmed:

```xml
<spectrum index="0" id="scan=19" defaultArrayLength="15">
  <referenceableParamGroupRef ref="CommonMS1SpectrumParams"/>
  <cvParam cvRef="MS" accession="MS:1000511" name="ms level" value="1"/>
  <cvParam cvRef="MS" accession="MS:1000127" name="centroid spectrum" value=""/>
  <cvParam cvRef="MS" accession="MS:1000528" name="lowest observed m/z"
           value="400.38999999999999" .../>
  <cvParam cvRef="MS" accession="MS:1000504" name="base peak m/z"
           value="445.34699999999998" .../>
  <scanList count="1">
    <scan instrumentConfigurationRef="LCQ_x0020_Deca">
      <cvParam cvRef="MS" accession="MS:1000016" name="scan start time"
               value="5.8905000000000003" unitName="minute" .../>
      <cvParam cvRef="MS" accession="MS:1000512" name="filter string"
               value="+ c NSI Full ms [ 400.00-1800.00]"/>
      <scanWindowList count="1">
        <scanWindow>
          <cvParam cvRef="MS" accession="MS:1000501"
                   name="scan window lower limit" value="400" .../>
          <cvParam cvRef="MS" accession="MS:1000500"
                   name="scan window upper limit" value="1800" .../>
        </scanWindow>
      </scanWindowList>
    </scan>
  </scanList>
  <binaryDataArrayList count="2">
    <binaryDataArray encodedLength="160" ...>
      <cvParam cvRef="MS" accession="MS:1000523" name="64-bit float" value=""/>
      <cvParam cvRef="MS" accession="MS:1000576" name="no compression" value=""/>
      <cvParam cvRef="MS" accession="MS:1000514" name="m/z array" .../>
      <binary>AAAAAAAAAAAAAAAAAADwPwAAAAAAAABAAAAAAAAACEAAAA...</binary>
    </binaryDataArray>
    ...
```

`index` is the position in the list (0-based), `id` is the source native ID
(`scan=19`), and `defaultArrayLength` is the number of points in each binary
array (15 here). `id="scan=19"` and `defaultArrayLength="0"` also appear for
`scan=21`, a spectrum with no arrays.

**Binary arrays.** Each `<binaryDataArray>` carries three CV terms in order:
the numeric type, the compression, and the kind of array. The `<binary>`
element is base64 text. In `tiny.pwiz.1.1.mzML` both arrays are 64-bit floats
with no compression, `encodedLength="160"` for 15 values (15 x 8 = 120 bytes,
which is 160 base64 characters). Decoding the first array as little-endian
doubles gives `0, 1, 2, ..., 14`; the second gives `15, 14, ..., 1`.

The other files show the variations:

| File | First spectrum arrays | Values |
|---|---|---|
| `tiny.pwiz.1.1.mzML` | 64-bit float, no compression, both | m/z 0 to 14, intensity 15 to 1 |
| `small.pwiz.1.1.mzML` | m/z 64-bit float, intensity 32-bit float, no compression | 19914 points |
| `testdata.mzml` | 32-bit float, zlib compression, both | 1111 points |

For `testdata.mzml`, the first m/z array has `encodedLength="5160"`. Base64
decoding gives a 3869-byte zlib stream; inflating it gives 4444 bytes, which
is 1111 x 4 bytes, and unpacking as little-endian 32-bit floats starts at
`71.0855865, 78.2072983, 78.9088898, 79.1732635`. `small.pwiz.1.1.mzML` has
48 spectra, 19914 points in its first, with a 64-bit m/z array and a 32-bit
intensity array. The two arrays in one spectrum need not have the same
width.

### Things a reader must cope with

- **Wrappers and namespaces.** All three files use a default namespace and an
  `<indexedmzML>` root. `small.pwiz.1.1.mzML` has `version=""` on `<mzML>`;
  `tiny` declares ISO-8859-1 and `testdata` declares UTF-8. Do not rely on
  the schemaLocation URL alone to pick a parser version.
- **Referenceable parameter groups.** `tiny.pwiz.1.1.mzML` stores shared
  CV terms in `<referenceableParamGroupList>` and refers to them by id.
  Missing those references hides `MS1 spectrum` and `positive scan`.
- **Compressed base64.** Compression is selected per array by
  `MS:1000574` (zlib) or `MS:1000576` (none). `encodedLength` is the length
  of the base64 text, not of the decoded or inflated bytes. Use
  `defaultArrayLength` and the CV type to check the inflated size.
- **Different numeric types.** `tiny.pwiz.1.1.mzML` stores both arrays as
  64-bit doubles, `small.pwiz.1.1.mzML` mixes 64-bit m/z with 32-bit
  intensity, and `testdata.mzml` uses 32-bit for both.
- **Truncated and stale index data.** `testdata.mzml` declares
  `<spectrumList count="8761">` but contains only 12 `<spectrum>` elements
  (scan 1 to scan 12). Its `<indexList>` has 11 spectrum offsets (scan 1 to
  scan 11 only), and its `<indexListOffset>` is 52972371 while the file is
  82234 bytes long. Parse the spectrum list from the XML rather than
  trusting the counts and offsets in this excerpt.

## Sources

- [HUPO-PSI mzML page](https://www.psidev.info/mzml) and
  [PSI mass spectrometry](https://www.psidev.info/groups/mass-spectrometry):
  the standard and its controlled vocabulary.
- [ProteoWizard pwiz repository](https://github.com/ProteoWizard/pwiz):
  source of `tiny.pwiz.1.1.mzML` and `small.pwiz.1.1.mzML`, and of
  `msconvert`, which reads and writes mzML.
- [matchms](https://github.com/matchms/matchms): source of `testdata.mzml`
  and its test data.
