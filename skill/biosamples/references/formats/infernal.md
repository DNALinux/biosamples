# Infernal

Infernal (INFERence of RNA ALignment, Eddy lab, 2002–) searches RNA profiles with
covariance models; cmsearch/cmscan emit the same text and tabular (`--tblout`) layouts as
HMMER, plus clan-overlap summaries for large screens (Rfam uses them).

**Files here (4):**

```text
README.md                                                         6.7 KB
cmscan_115_IRES_5S_U2_Yeast.tbl                                   1.5 KB
cmsearch_114_5S_Yeast.tbl                                         2.1 KB
cmsearch_114_5S_Yeast.txt                                        12.4 KB
```

**Where they come from:** `cmsearch_114…txt`/`.tbl`, `cmscan_115…tbl` from [Biopython Tests/Infernal](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** Format reference: the [Infernal user guide](http://eddylab.org/software/infernal/).

## The format, hits and alignments

`cmsearch_114_5S_Yeast.txt` is a text report from Infernal 1.1.4
(Dec 2020). It starts with comment lines giving the command inputs, the
reporting threshold and the thread count:

```text
# cmsearch :: search CM(s) against a sequence database
# INFERNAL 1.1.4 (Dec 2020)
# query CM file:                         RF00001.cm
# target sequence database:              GCA_000146045.2.fasta
# tabular output of hits:                cmsearch_114_5S_Yeast.tbl
# sequence reporting threshold:          score >= 38
# number of worker threads:              56

Query:       5S_rRNA  [CLEN=119]
Accession:   RF00001
Description: 5S ribosomal RNA
Hit scores:
 rank     E-value  score  bias  sequence                 start    end   mdl trunc   gc  description
 ----   --------- ------ -----  ----------------------- ------ ------   --- ----- ----  -----------
  (1) !   1.6e-18   88.8   0.0  ENA|BK006945|BK006945.2 459676 459796 +  cm    no 0.52  TPA_inf: Saccharomyces cerevisiae S288C chromosome XII
```

There are six hit rows, all on the same yeast chromosome XII sequence
`ENA|BK006945|BK006945.2`, with scores from 88.8 down to 83.2 and E-values
from 1.6e-18 to 4.4e-17. The `!` marks a hit that passed the reporting
threshold. The model coordinate columns `mdl` and `mdl from`/`mdl to` are
HMM-style columns in the text table; the `sequence` column names the
target sequence.

After the hit table, "Hit alignments:" gives one aligned block per hit.
The first block starts:

```text
>> ENA|BK006945|BK006945.2  TPA_inf: Saccharomyces cerevisiae S288C chromosome XII, complete sequence.
 rank     E-value  score  bias mdl mdl from   mdl to       seq from      seq to       acc trunc   gc
 ----   --------- ------ ----- --- -------- --------    ----------- -----------      ---- ----- ----
  (1) !   1.6e-18   88.8   0.0  cm        1      119 []      459676      459796 + .. 0.99    no 0.52

                                 (((((((((,,,,<<-<<<<<---<<--<<<<<<______>>-->>>.>-->>---->>>>>-->><<<-<<---.-<-< CS
                  5S_rRNA      1 gccuGcggcCAUAccagcgcgaAagcACcgGauCCCAUCcGaACuCc.gAAguUAAGcgcgcUugggCcagggUA.GUAc 78
                                 G::UGC:GCCAUA:C :C::GAAAGCACCG :UCCC+UCCGA C: C G AGUUAAGC::G: +G:GCC G:    GUA
  ENA|BK006945|BK006945.2 459676 GGUUGCGGCCAUAUCUACCAGAAAGCACCGUUUCCCGUCCGAUCAACuGUAGUUAAGCUGGUAAGAGCCUGACCGaGUAG 459755
                                 ***********************************************99***********************8756**** PP
```

The alignment lines are the model consensus structure (`CS`), the model
sequence, a match line with `:` and `+` for matches, the target sequence
and a posterior probability line (`PP`, digits and `*`). Lower-case letters
in the target sequence mark insertions relative to the model, `-` marks
gaps and coordinates are printed at the ends of each line.

**Tabular outputs.** The two `.tbl` files use `--tblout` column layouts.
`cmsearch_114_5S_Yeast.tbl` has 6 rows and the same three-column header
pattern as HMMER:

```text
#target name         accession query name           accession mdl mdl from   mdl to seq from   seq to strand trunc pass   gc  bias  score   E-value inc description of target
#------------------- --------- -------------------- --------- --- -------- -------- -------- -------- ------ ----- ---- ---- ----- ------ --------- --- ---------------------
ENA|BK006945|BK006945.2 -         5S_rRNA              RF00001    cm        1      119   459676   459796      +    no    1 0.52   0.0   88.8   1.6e-18 !   TPA_inf: Saccharomyces cerevisiae S288C chromosome XII, complete sequence.
```

The footer after the data rows records `# Program: cmsearch`, `# Version:
1.1.4 (Dec 2020)`, `# Pipeline mode: SEARCH`, the query and target files,
the `Option settings: cmsearch --tblout ... -T 38.0 RF00001.cm ...`, the
date and `# [ok]`.

`cmscan_115_IRES_5S_U2_Yeast.tbl` has 5 rows and was produced by
`cmscan` version 1.1.5 (Sep 2023), pipeline mode `SCAN`. Its columns have
the same names but the roles are reversed: the target names are models
(`U2`, `RF00004`, `5S_rRNA`, `RF00001`) and the query is the sequence
(`ENA|BK006935|BK006935.2`, `ENA|BK006936|BK006936.2`,
`ENA|BK006937|BK006937.2`). Several rows have `strand` `-` and descending
sequence coordinates (for example `U2` from `196571` to `196389`). The `inc` column
is `!` for the strong hit (`score 98.7`, `E-value 1.2e-20`) and `?` for
weaker hits (scores 11.1 to 14.1).

### Things a reader must cope with

- **`cmsearch` versus `cmscan` direction.** In `cmsearch` the model is the
  query and sequences are targets; in `cmscan` the models are targets and
  sequences are queries. Check the footer's `Program` and `Pipeline mode`
  lines, and inspect the target and query columns rather than assuming.
- **Strand and coordinates.** A `-` strand hit writes `seq from` greater
  than `seq to`, as in the `U2` rows `196571` to `196389`. The model
  coordinates always run from `mdl from` to `mdl to`.
- **Significance markers.** The `inc` column carries `!` or `?`. Do not
  treat every row as equally significant; the score and E-value columns
  carry the numbers.
- **Text versus tabular.** The text report has hit tables, alignment blocks
  with structure characters (`CS`, `PP`, parentheses, `<`, `>`) and wrapped
  coordinates. The tabular file has one line per hit; use the footer lines
  for version and option provenance.
- **Comment lines and footer.** Both `.tbl` files start with lines beginning
  `#` and end with metadata comments and `# [ok]`. Strip or parse those
  separately from data rows.

## Sources

- [Infernal download and documentation](http://eddylab.org/software/infernal/):
  the Infernal user guide and format documentation.
- [EddyRivasLab/infernal](https://github.com/EddyRivasLab/infernal):
  Infernal source and examples.
- [Biopython Tests/Infernal](https://github.com/biopython/biopython/tree/master/Tests/Infernal):
  the directory holding the three Infernal output files.
