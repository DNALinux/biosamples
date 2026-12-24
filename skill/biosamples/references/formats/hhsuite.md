# HH-suite reports

.hhr is the output report of HHblits/HHsearch (Söding 2005; HH-suite, Remmert et
al. 2011): a header, a summary table of profile-HMM hits, and per-hit alignments with
secondary structure predictions. It is the working file of protein fold-recognition
pipelines and the input of `reformat.pl`, HHalign, and web servers.

**Files here (2):**

```text
2uvo_hhblits.hhr                                                 37.2 KB
README.md                                                         5.6 KB
```

**Where they come from:** `2uvo_hhblits.hhr` from [Biopython Tests/HHsuite](https://github.com/biopython/biopython/tree/master/Tests/HHsuite).

**Reference files:** Format reference: the [HH-suite manual](https://github.com/soedinglab/hh-suite/wiki).

## The format, header, hit table and alignments

`2uvo_hhblits.hhr` is one HHblits report. It starts with key-value header
lines, a blank line, a ranked hit table, and then one section per hit:

```text
Query         2UVO:A|PDBID|CHAIN|SEQUENCE
Match_columns 171
No_of_seqs    1560 out of 4005
Neff          8.3
Searched_HMMs 34
Date          Fri Feb 15 16:34:13 2019
Command       hhblits -i 2uvoAh.fasta -d /pdb70

 No Hit                             Prob E-value P-value  Score    SS Cols Query HMM  Template HMM
  1 2uvo_A Agglutinin isolectin 1; 100.0 3.7E-34 4.8E-38  210.3   0.0  171    1-171     1-171 (171)
  2 2wga   ; lectin (agglutinin);   99.9 1.1E-30 1.4E-34  190.4   0.0  162    2-169     2-163 (164)
  3 1ulk_A Lectin-C; chitin-bindin  99.8 5.2E-24 6.6E-28  148.2   0.0  120    1-124     2-121 (126)
```

There are 32 rows, numbered 1 to 32. Each row gives a hit number, the
template name and description, probability, E-value, P-value, score, `SS`,
number of aligned columns, and the query and template HMM ranges. The
number in parentheses at the end is the template length (`(171)` for
`2uvo_A`). Repeated templates appear in separate rows for different
aligned regions, for example `2uvo_A` in rows 1 and 5 and `1ulk_A` in rows
3 and 4.

**One hit alignment.** After the summary table, `No 1  ` introduces the
first hit. The description line (wrapped and shortened here) is followed
by a line of statistics and then 80-column alignment blocks:

```text
No 1
>2uvo_A Agglutinin isolectin 1; carbohydrate-binding protein, hevein domain,
  chitin-binding, GERM agglutinin, chitin-binding protein; HET: NDG NAG GOL;
  1.40A {Triticum aestivum} PDB: 1wgc_A* 2cwg_A* ... 1t0w_A*
Probab=99.95  E-value=3.7e-34  Score=210.31  Aligned_cols=171  Identities=100%  Similarity=2.050  Sum_probs=166.9

Q 2UVO:A|PDBID|C    1 ERCGEQGSNMECPNNLCCSQYGYCGMGGDYCGKGCQNGACWTSKRCGSQAGGATCTNNQCCSQYGYCGFGAEYCGAGCQG   80 (171)
Q Consensus         1 ~~cg~~~~~~~c~~~~CCs~~g~CG~~~~~c~~~c~~~~c~~~~~Cg~~~~~~~c~~~~CCs~~g~CG~~~~~c~~~c~~   80 (171)
                      ||||++.++..||++.|||+|+|||.+.+||+++||.+.|++..+|+++++.++|....|||.++||+.+.+||+.+||.
T Consensus         1 ~~cg~~~~~~~c~~~~CCS~~g~Cg~~~~~Cg~gC~~~~c~~~~~cg~~~~~~~c~~~~CCs~~g~Cg~~~~~c~~~c~~   80 (171)
T 2uvo_A            1 ERCGEQGSNMECPNNLCCSQYGYCGMGGDYCGKGCQNGACWTSKRCGSQAGGATCTNNQCCSQYGYCGFGAEYCGAGCQG   80 (171)
T ss_dssp             CBCBGGGTTBBCGGGCEECTTSBEEBSHHHHSTTCCBSSCSSCCBCBGGGTTBCCSTTCEECTTSBEEBSHHHHSTTCCB
T ss_pred             CCCCCCCCCcCCCCCCeeCCCCeECCCcccccCCccccccccccccCcccCCcccCCccccCCCceeCCCccccCCCccc
Confidence            79999999999999999999999999999999999999999999999999999999999999999999999999999999
```

Lines starting `Q ` are the query (`2UVO:A`), lines starting `T ` are the
template (`2uvo_A`), `Consensus` lines summarize the profile, and the bare
line between query and template shows identical residues (`|`), similar
residues (`+`) and gaps (spaces or `-`). `T ss_dssp` is the template's DSSP
secondary structure, `T ss_pred` the predicted secondary structure, and
`Confidence` is a digit scale from 0 to 9. Alignment blocks cover columns
1 to 80, 81 to 160 and 161 to 171, with the full-length coordinate in
parentheses. The file ends with `Done!`.

For hit 2 (`2wga`, an NMR structure), the `T ss_dssp` line is absent and
`2wga` has `X` residues in unresolved positions. Hit 1 is exact
(`Identities=100%`, `Score=210.31`) against the query.

### Things a reader must cope with

- **Summary table and alignments are separate.** The top table has one line
  per hit; the `No N` blocks below repeat the hits with full alignments and
  statistics. Use the hit number to join them.
- **Multiple alignments per template.** The same template can occur more
  than once with different query and template ranges (`2uvo_A` in rows 1
  and 5, `1ulk_A` in rows 3 and 4). Hit number is unique, template name is
  not.
- **Secondary-structure lines are optional.** `T ss_dssp` appears for
  structures with DSSP assignments but is missing for the NMR template
  `2wga`; `T ss_pred` is still present. Residues without coordinates are
  written `X`.
- **Alignment wrapping.** Each alignment is split into fixed-width blocks,
  usually 80 columns, with the total length in parentheses. Gap characters
  align columns across query, consensus, template, secondary structure and
  confidence lines.
- **Trailing terminator and header spacing.** Header lines use names such
  as `Match_columns`, `No_of_seqs`, `Neff`, `Searched_HMMs`, `Date` and
  `Command`; the report ends with `Done!`. Description lines can wrap onto
  several lines before the `Probab=` line.

## Sources

- [HH-suite wiki](https://github.com/soedinglab/hh-suite/wiki): the
  HH-suite format and user documentation.
- [soedinglab/hh-suite](https://github.com/soedinglab/hh-suite): source and
  example data for HHblits and HHsearch.
- [Biopython Tests/HHsuite](https://github.com/biopython/biopython/tree/master/Tests/HHsuite):
  the directory holding `2uvo_hhblits.hhr`.
