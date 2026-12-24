# HMMER outputs

HMMER3 (Eddy lab) emits three textual result styles: the long-form text report,
the `--tblout` tabular summary, and the `--domtblout` domain table (used downstream by
hmmscan-style annotation pipelines, e.g. to build eggNOG/Pfam summaries). This folder
also holds a `.ali` stockholm-style profile alignment used for hmmbuild.

**Files here (6):**

```text
README.md                                                         7.6 KB
domtab_30_hmmscan_001.out                                         3.3 KB
domtab_30_hmmsearch_001.out                                       4.1 KB
tab_30_hmmscan_001.out                                            2.2 KB
text_20_hmmsearch_001.out                                       148.8 KB
text_21_hmmpfam_001.out                                           1.9 KB
```

**Where they come from:** `tab_30_hmmscan…`, `domtab_30…`, `text_20…`, `text_21…` from [Biopython Tests/Hmmer](https://github.com/biopython/biopython/tree/master/Tests); `globins45.ali` from [Biopython Tests/Stockholm](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** Format reference: the [HMMER User Guide](http://eddylab.org/software/hmmer/Userguide.pdf).

## The format, three output styles

The six files in this folder are output reports. There is no `.hmm` profile
or `.ali` alignment file present. Two files are HMMER3-style tabular output
(`tab_30_hmmscan_001.out` and the two `domtab_30...` files); the other two
are older HMMER 2 text reports.

**`--tblout` summary.** `tab_30_hmmscan_001.out` starts with three comment
lines beginning `#`. The first names the column groups, and the second lists
the columns:

```text
#                                                               --- full sequence ---- --- best 1 domain ---- --- domain number estimation ----
# target name        accession  query name           accession    E-value  score  bias   E-value  score  bias   exp reg clu  ov env dom rep inc description of target
#------------------- ---------- -------------------- ---------- --------- ------ ----- --------- ------ -----   --- --- --- --- --- --- --- --- ---------------------
Globin               PF00042.17 gi|4885477|ref|NP_005359.1| -              6e-21   74.6   0.3   9.2e-21   74.0   0.2   1.3   1   0   0   1   1   1   1 Globin
Ig_3                 PF13927.1  gi|126362951:116-221 -            1.4e-09   38.2   0.4   2.1e-09   37.6   0.3   1.3   1   0   0   1   1   1   1 Immunoglobulin domain
```

It has 10 data rows. In `hmmscan`, the target is the profile HMM (`Globin`,
accession `PF00042.17`) and the query is the protein
(`gi|4885477|ref|NP_005359.1|`). The first block of numbers is the
full-sequence E-value, score and bias;
the second is the best domain; the remaining short fields count domains.
Descriptions are free text at the end of the line and contain spaces.

**`--domtblout` domain table.** The files
`domtab_30_hmmscan_001.out` and `domtab_30_hmmsearch_001.out` add `tlen`
(target length), `qlen` (query length), domain number `#` and `of`, conditional
and independent E-values, and HMM, alignment and envelope coordinates:

```text
# target name         accession   tlen query name           accession   qlen   E-value  score  bias   #  of  c-Evalue  i-Evalue  score  bias  from    to  from    to  from    to  acc description of target
sp|Q9WUT3|KS6A2_MOUSE -            733 Pkinase              PF00069.17   260  8.4e-147  492.3   0.0   1   2   4.6e-75   3.5e-70  241.2   0.0     1   260    59   318    59   318 0.95 Ribosomal protein S6 kinase alpha-2 OS=Mus musculus GN=Rps6ka2 PE=2 SV=1
sp|Q9WUT3|KS6A2_MOUSE -            733 Pkinase              PF00069.17   260  8.4e-147  492.3   0.0   2   2   1.5e-77   1.1e-72  249.3   0.0     1   260   415   672   415   672 0.97 Ribosomal protein S6 kinase alpha-2 OS=Mus musculus GN=Rps6ka2 PE=2 SV=1
```

`domtab_30_hmmsearch_001.out` has 14 data rows, two per protein hit
(domain 1 of 2 and 2 of 2 for each kinase). `domtab_30_hmmscan_001.out` has
13 rows. In `hmmsearch` the target is the sequence (`sp|Q9WUT3|...`) and the
query is the HMM (`Pkinase`, `PF00069.17`); this is the reverse of
`hmmscan`. Neither tabular file contains a version line or a trailing
footer.

**Text reports.** `text_20_hmmsearch_001.out` is explicitly HMMER 2.0
(June 1998) and `text_21_hmmpfam_001.out` is HMMER 2.1.1 (Dec 1998). They
have a banner, run parameters, score tables, domain tables and alignment
blocks separated by punctuation. The small `text_21_hmmpfam_001.out` begins:

```text
hmmpfam - search a single seq against HMM database
HMMER 2.1.1 (Dec 1998)
HMM file:                 pfam
Sequence file:            /home/birney/src/wise2/example/road.pep
Query:  roa1_drome

Scores for sequence family classification (score includes all domains):
Model    Description                                    Score    E-value  N
-------- -----------                                    -----    ------- ---
SEED                                                    146.1    6.3e-40   2

Parsed for domains:
Model    Domain  seq-f seq-t    hmm-f hmm-t      score  E-value
-------- ------- ----- -----    ----- -----      -----  -------
SEED       1/2      33   103 ..     1    77 []    71.2  2.2e-17
SEED       2/2     124   194 ..     1    77 []    75.5  1.1e-18
```

The alignment block for the same domain uses `*->` and `<-*` to mark the
model ends and writes three lines per block (model consensus, match symbols,
sequence):

```text
SEED: domain 1 of 2, from 33 to 103: score 71.2, E = 2.2e-17
                   *->lfVgNLppdvteedLkdlFskfGpivsikivrDiiekpketgkskGf
                      lf+g+L + +t+e Lk++F+k G iv++ +++D     + t++s+Gf
  roa1_drome    33    LFIGGLDYRTTDENLKAHFEKWGNIVDVVVMKD-----PRTKRSRGF 74
```

`text_20_hmmsearch_001.out` has the same idea in the older hmmsearch
layout: a "Scores for complete sequences" table, a "Parsed for domains"
table, alignment blocks, and a tail with "Whole sequence top hits" and
"Domain top hits" reports. It ends with model statistics (`lambda =
0.2314`, a chi-square statistic and totals of 751 and 1215 hits). The
hmmpfam file ends with `//`.

### Things a reader must cope with

- **Query and target are swapped.** In `hmmscan` the target name is the HMM
  and the query name is the sequence (`tab_30_hmmscan_001.out`). In
  `hmmsearch` the target name is the sequence and the query name is the HMM
  (`domtab_30_hmmsearch_001.out`). Column positions are similar, but the
  biological roles differ.
- **Full-sequence and domain scores are separate.** Tabular files contain
  both a full-sequence E-value/score and one or more domain E-value/score
  columns. A protein can have several rows for several domains, as the two
  `KS6A2_MOUSE` rows show.
- **HMMER 2 text is not HMMER 3 tabular.** The `text_20` and `text_21`
  files are human-readable reports with different versions (2.0 and 2.1.1)
  and alignment blocks. They cannot be split on whitespace like the
  HMMER3 tabular tables.
- **Comments, spacing and descriptions.** Tabular files begin with `#`
  comment lines; the description at the end may contain spaces and is
  absent or `-` in other fields such as accession. Fields are aligned by
  whitespace, not tabs in the header section.
- **No version in tabular files.** The tabular outputs do not state which
  HMMER release wrote them; only the text reports print explicit version
  banners.

## Sources

- [HMMER User Guide](http://eddylab.org/software/hmmer/Userguide.pdf):
  the HMMER3 output formats and tabular column definitions.
- [EddyRivasLab/hmmer](https://github.com/EddyRivasLab/hmmer): HMMER source
  and documentation.
- [Biopython Tests](https://github.com/biopython/biopython/tree/master/Tests):
  source of the HMMER output examples.
