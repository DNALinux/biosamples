# NIST MSP

MSP (NIST MS Search, from the NIST/EPA/NIH mass spectral library 1998) encodes
spectral libraries as `Name: /Comment:/Num Peaks:` records — the dominant library format
for GC/LC-MS matching, consumed by NIST search, MS-DIAL, MZmine, GNPS export.

**Files here (3):**

```text
MoNA-export-GC-MS-first10.msp                                    11.3 KB
README.md                                                         4.2 KB
massbank_five_spectra.msp                                         3.5 KB
```

**Where they come from:** `MoNA-export-GC-MS-first10.msp`, `massbank_five_spectra.msp` from [matchms test spectra](https://github.com/matchms/matchms/tree/master/tests/testdata).

**Reference files:** Format reference: NIST MS Search documentation (and matchms' MSP importer).

## The format, one library record per block

An MSP file is a list of records separated by a blank line. Each record has
`Field: value` metadata lines, a `Num Peaks:` line, and exactly that many
peak lines. `massbank_five_spectra.msp` has 5 records and
`MoNA-export-GC-MS-first10.msp` has 10.

A short record from `massbank_five_spectra.msp`:

```text
Name: ADP
Synon: Adenosine-5'-diphosphate Di(monocyclohexylammonium)salt
DB#: PS010904
InChIKey: XTWYTFMLZFPYCI-UHFFFAOYSA-N
InChI: InChI=1S/C10H15N5O10P2/c11-8-5-9(13-2-12-8)15(3-14-5)10-7(17)6(16)4(24-10)1-23-27(21,22)25-26(18,19)20/h2-4,6-7,10,16-17H,1H2,(H,21,22)(H2,11,12,13)(H2,18,19,20)
SMILES: C1=NC2=C(C(=N1)N)N=CN2C3C(C(C(O3)COP(=O)(O)OP(=O)(O)O)O)O
Spectrum_type: MS2
PrecursorMZ: 428.31
Instrument_type: LC-ESI-QQ
Instrument: TQD, Waters
Ion_mode: POSITIVE
Collision_energy: 40
Formula: C10H15N5O10P2
MW: 427
ExactMass: 427.207
Comments: Parent=428.31
Splash: splash10-000i-0900000000-49c12af0e867a5a1e51e
Num Peaks: 2
135.0 83
136.0 999
```

The `Num Peaks: 2` line is followed by two `m/z intensity` pairs, separated
by spaces. Four of the five MassBank records also carry `Precursor_type`
(for example `[M-H]-` and `[M+H]+`), which the first record lacks.

A record from `MoNA-export-GC-MS-first10.msp` has a different field set:

```text
Name: 1-NITROPYRENE
Synonym: 1-NITROPYRENE
DB#: JP000001
InChIKey: ALRLPDGCPYIVHP-UHFFFAOYSA-N
MW: 247.063328528
Formula: C16H9NO2
PrecursorMZ: 0
Comments: "accession=JP000001" "author=KOGA M, UNIV. OF OCCUPATIONAL AND ENVIRONMENTAL HEALTH" "license=CC BY-NC-SA" "exact mass=247.06333" ... "instrument type=EI-B" "ms level=MS1" "ion type=[M]+*" ...
Num Peaks: 75
51 2.66
55 8
57 7.33
...
202 3.04
```

All 10 MoNA records have the same nine metadata fields (`Name`, `Synonym`,
`DB#`, `InChIKey`, `MW`, `Formula`, `PrecursorMZ`, `Comments`, `Num Peaks`).
MassBank records have 18 fields, or 19 where `Precursor_type` appears, and
include `InChI`, `SMILES`, `Spectrum_type`, `Instrument_type`,
`Instrument`, `Ion_mode`, `Collision_energy`, `ExactMass`, `Comments` and
`Splash`.

### Things a reader must cope with

- **Field names differ by library.** MassBank uses `Synon:` while MoNA uses
  `Synonym:`. MassBank records add `InChI`, `SMILES`, `Splash` and
  instrument fields; MoNA packs its metadata into `Comments:` as a series
  of quoted `"key=value"` pairs.
- **Quoted comments contain spaces and quotes.** The MoNA `Comments:` line
  mixes values with spaces (`"... UNIV. OF OCCUPATIONAL AND ENVIRONMENTAL
  HEALTH"`) and punctuation. A simple split on whitespace will break it.
- **Record boundaries come from `Num Peaks`.** Each record ends with
  `Num Peaks:` plus that number of peak lines, and a blank line follows the
  last peak. A reader should count peaks rather than treating every blank
  line as a record boundary.
- **Peak columns and precision vary.** Peaks are space-separated `m/z
  intensity` pairs. MassBank records here use decimal m/z values such as
  `135.0`, while the MoNA records use integers such as `51`; intensities
  range from small values to `999` or `99.99`.
- **Missing metadata is not empty.** `PrecursorMZ: 0` appears in the MoNA
  records (for example `1-NITROPYRENE`), and optional fields simply are
  absent from some records.

## Sources

- [NIST Mass Spectrometry Data Center](https://chemdata.nist.gov/):
  NIST MS Search and its mass spectral library formats.
- [matchms](https://github.com/matchms/matchms): source of both MSP files
  and its MSP importer, which parses the fields shown above.
