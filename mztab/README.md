# mzTab

mzTab (HUPO-PSI, 2016) is the tab-flavoured results table linking MS identifications
and quantifications to external references — MTD metadata lines, PRH/PEP/PSM/EM… sections.
Consumed by Proteome Discoverer, PRIDE, MSstats, and reporting pipelines.

**Files here (4):**

```text
Cytidine.mzTab                                                    2.1 KB
MTBLS2.mztab                                                      4.5 KB
PRIDE_Exp_Complete_Ac_1643.xml-mztab.txt                        257.8 KB
README.md                                                         6.1 KB
```

**Where they come from:** `PRIDE_Exp_Complete_Ac_1643.xml-mztab.txt`, `Cytidine.mzTab`, `MTBLS2.mztab` from [HUPO-PSI mzTab examples](https://github.com/HUPO-PSI/mzTab/tree/master/examples).

**Reference files:** Spec: [PSI mzTab-M 1.0](https://www.psidev.info/mztab) plus mzTab-M 2.0 for metabolomics.

## The format, tab-separated records

An mzTab file is a set of tab-separated tables one after another. Every line
starts with a three-letter record code, and the first field after it is a
key or column value. Here are the first lines of
`PRIDE_Exp_Complete_Ac_1643.xml-mztab.txt`:

```text
MTD	mzTab-version	1.0 rc5
MTD	mzTab-mode	Complete
MTD	mzTab-type	Identification
MTD	mzTab-ID	1643
```

`MTD` lines are metadata keys and values. Values that are controlled
vocabulary entries use the bracketed four-field form
`[CV label, accession, name, value]`; the fourth field can be empty:

```text
MTD	instrument[1]-name	[PRIDE, PRIDE:0000131, Instrument model, Micromass Q-TOF I]
MTD	software[1]	[MS, MS:1001456, analysis software, MassLynx v3.5]
MTD	fixed_mod[1]	[MS, MS:1002453, No fixed modifications searched, ]
MTD	variable_mod[1]	[MS, MS:1002454, No variable modifications searched, ]
```

The `COM` line is a comment noting that only variable modifications can be
reported when the original source is a PRIDE XML file.

**Protein and PSM sections.** This file declares `Complete` mode and has
276 `PRT` rows and 1696 `PSM` rows. Each table starts with a header line
that lists column names. The protein header starts `PRH`:

```text
PRH	accession	description	taxid	species	database	database_version	search_engine	best_search_engine_score[1]	search_engine_score[1]_ms_run[1]	num_psms_ms_run[1]	...
PRT	IPI00025512	null	9606	Homo sapiens (Human)	IPI human	2.31	[MS, MS:1001207, Mascot, ]	60.67	60.67	3	1	null	null	null	0.0
```

The PSM header starts `PSH` and has 18 columns:

```text
PSH	sequence	PSM_ID	accession	unique	database	database_version	search_engine	search_engine_score[1]	modifications	retention_time	charge	exp_mass_to_charge	calc_mass_to_charge	spectra_ref	pre	post	start	end
PSM	LFDQAFGLPR	17699	IPI00025512	null	IPI human	2.31	null	null	null	null	null	null	null	ms_run[1]:spectrum=17699	null	null	28	37
```

Many PSM fields are `null` in this export: charge, mass-to-charge values,
modifications and retention time are all missing. The `COM` line explains
why modifications and related fields are absent. The spectrum reference
`ms_run[1]:spectrum=17699` links back to `ms_run[1]-location`, which points
to an archived PRIDE mzData file.

**Small-molecule sections.** `Cytidine.mzTab` and `MTBLS2.mztab` use the
metabolomics section names `SMH` and `SML`. `Cytidine.mzTab` has one `SMH`
header and one `SML` row; `MTBLS2.mztab` has one `SMH` header and 18 `SML`
rows. The `SML` header in `Cytidine.mzTab` is:

```text
SMH	identifier	chemical_formula	smiles	inchi_key	description	exp_mass_to_charge	calc_mass_to_charge	charge	retention_time	taxid	species	database	database_version	spectra_ref	search_engine	best_search_engine_score[1]	modifications
SML	CHEBI:17562	C9H13N3O5	Nc1ccn([C@@H]2O[C@H](CO)[C@@H](O)[C@H]2O)c(=O)n1	UHDGCWIWMRVCDJ-XVFCMESISA-N	Cytidine	244.0928	null	1	193.25	null	null	ChEBI	109	null	[MS, MS:1001083, ms-ms search, MassBank]	977	CHEMMOD:2M+H,CHEMMOD:M-C5H8O4
```

`MTBLS2.mztab` has 18 `SML` rows from PubChem, all with `charge` 0 and
`smiles`, `inchi_key`, `spectra_ref` and `search_engine` set to `null`.
Its metadata includes the sample source `Arabidopsis thaliana` and lists
two contacts, each with name, affiliation and email.

| File | Version and mode | Sections and counts |
|---|---|---|
| `PRIDE_Exp_Complete_Ac_1643.xml-mztab.txt` | 1.0 rc5, Complete, Identification | 34 `MTD`, 1 `COM`, 1 `PRH`, 276 `PRT`, 1 `PSH`, 1696 `PSM` |
| `Cytidine.mzTab` | 1.0 rc5, Summary, Identification | 25 `MTD`, 1 `SMH`, 1 `SML` |
| `MTBLS2.mztab` | 1.0 rc5, Summary, Identification | 24 `MTD`, 1 `SMH`, 18 `SML` |

### Things a reader must cope with

- **Version and section names vary.** All three files declare
  `mzTab-version 1.0 rc5`. The two proteomics style files use `PRH`/`PRT`/
  `PSH`/`PSM`; the two small-molecule files use `SMH`/`SML`. Do not assume
  every mzTab file has every section.
- **Missing values are the string `null`.** Empty fields and absent values
  are written as `null` (for example `calc_mass_to_charge`, `charge`,
  `retention_time` and `taxid` in the files above). They are text, not
  empty fields.
- **Complete mode without PEP.** The PRIDE file declares `Complete` mode
  but contains only `PRH`/`PRT` and `PSH`/`PSM`; there are no `PEH` or `PEP`
  lines. The PRIDE export comment says only variable modifications can be
  reported from the source XML.
- **CV fields and pipe lists.** CV values are bracketed with four
  comma-separated fields, and lists such as `sample_processing[1]` join
  several bracketed terms with `|`. Some custom terms use empty CV labels,
  as in `[ , , CHEMMOD:2M+H, ]`.
- **Case and spacing.** `MTBLS2.mztab` writes `Software[2]` with a capital
  `S`, while other keys are lower case. Header column counts differ between
  sections; use the header line rather than fixed positions.

## Sources

- [HUPO-PSI mzTab repository](https://github.com/HUPO-PSI/mzTab) and its
  [examples directory](https://github.com/HUPO-PSI/mzTab/tree/master/examples):
  source of the three files and the format documentation.
- [HUPO-PSI mzTab specifications](https://www.psidev.info/groups/mztab):
  the PSI page for the mzTab specifications.
- [PSI mass spectrometry](https://www.psidev.info/groups/mass-spectrometry):
  the working group and controlled-vocabulary context.
