# mzXML

mzXML (Seattle Proteome Center/ISB, 2003, Pedrioli et al.) predates mzML and was
the original open LC-MS exchange format; largely superseded, still accepted everywhere
via ProteoWizard's msconvert.

**Files here (2):**

```text
README.md                                                         3.9 KB
testdata.mzXML                                                   18.0 KB
```

**Where they come from:** `testdata.mzXML` from [matchms test spectra](https://github.com/matchms/matchms/tree/master/tests).

**Reference files:** Legacy spec: [TPP mzXML docs](https://sashimi.sourceforge.net/schema_revision/mzXML_3.2/).

## The format, scan by scan

`testdata.mzXML` is in the mzXML 2.0 namespace
(`http://sashimi.sourceforge.net/schema_revision/mzXML_2.0`) with an indexed
schema location:

```xml
<?xml version="1.0" encoding="ISO-8859-1"?>
<mzXML
 xmlns="http://sashimi.sourceforge.net/schema_revision/mzXML_2.0"
 xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
 xsi:schemaLocation="http://sashimi.sourceforge.net/schema_revision/mzXML_2.0
   http://sashimi.sourceforge.net/schema_revision/mzXML_2.0/mzXML_idx_2.0.xsd">
 <msRun scanCount="2165" startTime="PT0.012935S" endTime="PT54.9903S">
  <parentFile fileName="file://F0060101.RAW"
              fileType="RAWData"
              fileSha1="d43871d3559ab8e066754c24522c9cc3a46b33b7"/>
```

The header also carries `<msInstrument>` (ThermoFinnigan LTQ Orbitrap XL,
ESI, ion trap, EMT detector) and `<dataProcessing centroided="1">` with
`ReadW` 1.1 as the conversion software. Times are ISO 8601 durations, such
as `PT348.146S`.

**Scan attributes.** The first scan is a full MS1 scan:

```xml
<scan num="217"
      msLevel="1"
      peaksCount="1148"
      polarity="-"
      scanType="Full"
      retentionTime="PT348.146S"
      lowMz="91.0039"
      highMz="1198.2"
      basePeakMz="343.067"
      basePeakIntensity="848424"
      totIonCurrent="2.73435e+006">
```

Nested inside it is `scan num="218"` (`msLevel="2"`, `peaksCount="50"`,
`retentionTime="PT349.208S"`, `collisionEnergy="0"`). Inside scan 218 are
the MS3 scans 219, 220 and 221. mzXML nests child scans inside their
precursor scan, so the five scan elements form a tree rather than a flat
list.

**Peaks.** Peak data is one base64 string on `<peaks>`, annotated with its
own attributes:

```xml
<peaks precision="32"
       byteOrder="network"
       pairOrder="m/z-int">QrYB/UODF9hCtg+CRC48DkK2yE..."
```

`precision="32"` means 32-bit floats, `byteOrder="network"` means big-endian
on disk, and `pairOrder="m/z-int"` means alternating m/z and intensity values
in one array. The first scan has 1148 pairs, so the decoded data is 2296
floats or 9184 bytes. The first pairs are `(91.00388, 262.18628)`,
`(91.03029, 696.93835)` and `(91.39113, 247.23436)`.

### Things a reader must cope with

- **Nested scans.** Scan 217 (MS1) contains scan 218 (MS2), which contains
  scans 219, 220 and 221 (MS3). A parser that treats `<scan>` as flat or
  assumes `</scan>` closes the current level will misread the hierarchy.
- **Truncated run.** `<msRun scanCount="2165">` announces 2165 scans, but
  the file contains only five scan elements (`num` 217 to 221). Treat
  `scanCount` as metadata from the original run, not as a row count.
- **Byte order and type.** Peak arrays here are big-endian 32-bit floats,
  unlike mzML byte arrays, which are little-endian. `byteOrder` and
  `precision` are attributes of `<peaks>` and can differ in other files.
- **Interleaved pairs.** `pairOrder="m/z-int"` means one array of alternating
  values, not two separate arrays as in mzML.

## Sources

- [matchms](https://github.com/matchms/matchms): source of `testdata.mzXML`
  and its test data.
- [ProteoWizard pwiz](https://github.com/ProteoWizard/pwiz): `msconvert`,
  which converts mzXML to mzML and other formats.
- [TPP Sashimi project on SourceForge](https://sourceforge.net/projects/sashimi/):
  the Seattle Proteome Center pipeline project that maintained the legacy
  mzXML and pepXML schemas.
