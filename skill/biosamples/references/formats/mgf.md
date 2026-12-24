# MGF

MGF (Mascot Generic Format, Matrix Science, late 1990s) is the plain-text peak list:
BEGIN IONS/BEGIN_IONS headers with PEPMASS, RTINSECONDS, TITLE metadata and m/z intensity
pairs; the input of Mascot, MS-GF+, Comet, MaxQuant and every spectra-matching tool.

**Files here (3):**

```text
README.md                                                         4.0 KB
pesticides.mgf                                                  149.2 KB
testdata.mgf                                                     35.0 KB
```

**Where they come from:** `pesticides.mgf`, `testdata.mgf` from [matchms test spectra](https://github.com/matchms/matchms/tree/master/tests/testdata).

**Reference files:** Format reference: [Matrix Science MGF](https://www.matrixscience.com/help/data_file_help.html).

## The format, one block per spectrum

An MGF file is a sequence of `BEGIN IONS` and `END IONS` delimiters. Between
them are metadata lines of the form `KEY=value`, followed by peak lines.
`pesticides.mgf` has 76 blocks and `testdata.mgf` has 30. The first block of
`pesticides.mgf` is:

```text
BEGIN IONS
PEPMASS=183.057
CHARGE=1
MSLEVEL=2
SOURCE_INSTRUMENT= -Q-Exactive Plus Orbitrap Res 70k
FILENAME=Pesticide_Mix6_neg.mzXML
SEQ=*..*
IONMODE=negative
ORGANISM=GNPS-COLLECTIONS-PESTICIDES-NEGATIVE
NAME=Pesticide6_Fuberidazole_C11H8N2O_2-(2-Furyl)-1H-benzimidazole M-H
PI=Dorrestein/Touboul
DATACOLLECTOR=lfnothias
SMILES=C1=CC=C2C(=C1)NC(=N2)C3=CC=CO3
...
SPECTRUMID=CCMSLIB00001058235
SCANS=675
70.786774	213.612045
72.976173	241.782242
94.917038	10964.588867
...
END IONS
```

`PEPMASS` is the precursor m/z and `CHARGE` its charge. In both files here
`PEPMASS` holds one number; no second intensity value appears. `CHARGE`
values across the two files are `1` (101 blocks), `1+` (2), `1-` (1), `0`
(1) and `-1` (1). `MSLEVEL=2` is present in every block of both files.

The first block of `testdata.mgf` shows the GNPS-style metadata and a
quoted InChI:

```text
BEGIN IONS
PEPMASS=898.727
CHARGE=0
MSLEVEL=2
SOURCE_INSTRUMENT=DI-ESI-Orbitrap
FILENAME=f.pphapale/EMBL_MCF/1,2-Dierucoyl-sn-glycero-3-phosphocholine2.mzXML;
SEQ=*..*
IONMODE=n/a
ORGANISM=GNPS-EMBL-MCF
NAME=1,2-Dierucoyl-sn-glycero-3-phosphocholine M+H
INCHI=InChI=1S/C26H52NO7P/c1-5-6-7-8-9-10-11-12-13-14-15-16-17-18-19-20-26(29)32-23-25(28)24-34-35(30,31)33-22-21-27(2,3)4/h12-13,25,28H,5-11,14-24H2,1-4H3/b13-12-/t25-/m1/s1
...
66.137428	428881.90625
71.073753	3867711.75
86.09819	69647360.0
END IONS
```

The metadata keys present in both files are `CHARGE`, `DATACOLLECTOR`,
`FILENAME`, `INCHI`, `INCHIAUX`, `IONMODE`, `LIBRARYQUALITY`, `MSLEVEL`,
`NAME`, `ORGANISM`, `PEPMASS`, `PI`, `PUBMED`, `SCANS`, `SEQ`, `SMILES`,
`SOURCE_INSTRUMENT`, `SPECTRUMID`, `SUBMITUSER` and `TAGS`.

### Things a reader must cope with

- **Delimiter spelling.** Both files in this folder use `BEGIN IONS` and
  `END IONS` with a space. No `BEGIN_IONS` or `END_IONS` occurs. Peak data
  ends only at `END IONS`; there is no peak-count header.
- **Charge formats vary.** `CHARGE` is written as `1`, `1+`, `1-`, `0` and
  `-1` in these files. Parse the sign and optional plus or minus instead of
  assuming an integer.
- **Extra metadata keys.** Beyond the usual mass and charge fields, these
  blocks carry GNPS library fields such as `ORGANISM`, `SMILES`, `INCHI`,
  `SPECTRUMID` and `LIBRARYQUALITY`. Values may be empty, `n/a`, quoted or
  contain spaces, commas and semicolons.
- **Peak lines are two columns.** In both files peaks are `m/z` and
  intensity separated by a tab, with no header line and no explicit pair
  count. The number of peaks must be found by reading until `END IONS`.
- **No blank-line requirement.** Blank lines may appear between blocks, but
  the block boundaries are the two delimiters, not blank lines.

## Sources

- [Matrix Science MGF data file help](https://www.matrixscience.com/help/data_file_help.html):
  the MGF syntax, metadata fields and block delimiters used here.
- [matchms](https://github.com/matchms/matchms): source of `pesticides.mgf`
  and `testdata.mgf` from its test data.
