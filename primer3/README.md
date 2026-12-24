# Primer3

Primer3 (Rozen & Skaletsky, Whitehead, 1996) designs PCR/multiplex/sequencing
primers. Its input format is a record of PRIMER_* key-value lines (as in the `template`
here, the classic `Boulder IO` style) and its outputs are similar records (the
`.primer3` files). Consumed by Primer3Plus, primer3-py, EMBOSS's eprimer3 wrappers.

**Files here (5):**

```text
NirK.primer3                                                      7.0 KB
README.md                                                         5.8 KB
bac_find.primer3                                                  0.9 KB
cds_forward.primer3                                               0.4 KB
template                                                          0.2 KB
```

**Where they come from:** `NirK.primer3`, `bac_find.primer3`, `cds_forward.primer3` from [Biopython Tests/Emboss](https://github.com/biopython/biopython/tree/master/Tests); `template` moved from the Py4Bio seed (Py4Bio).

**Reference files:** Format reference: the [Primer3 manual](https://primer3.org/manual.html).

## The format, Boulder IO input and eprimer3 reports

`template` is a Primer3 input record in Boulder IO style: one `key=value` per
line, with a line containing only `=` to terminate the record. The whole file:

```text
PRIMER_SEQUENCE_ID={title}
SEQUENCE_TEMPLATE={seq}
TARGET={pos},{win_size}
PRIMER_OPT_SIZE=18
PRIMER_MIN_SIZE=15
PRIMER_MAX_SIZE=20
PRIMER_NUM_NS_ACCEPTED=0
PRIMER_EXPLAIN_FLAG=1
PRIMER_PRODUCT_SIZE_RANGE={win_size}-{len_seq}
=
```

The braces mark placeholders (`{title}`, `{seq}`, `{pos}`, `{win_size}` and
`{len_seq}`) that a caller replaces before running Primer3; the file itself is
a template, not a completed input record. The keys set the sequence identifier,
template sequence, target position and window, primer sizes, allowed ambiguous
bases, explanation flag and product-size range, and the final `=` ends the
record.

The three `.primer3` files are not Primer3's own Boulder IO output. They are
EMBOSS `eprimer3` text reports. `cds_forward.primer3` starts:

```text
# PRIMER3 RESULTS FOR 26964-28647#

#                      Start  Len   Tm     GC%   Sequence

     FORWARD PRIMER     156   20  59.99  45.00  AAGCTTCTTGGCAGAAACCA
```

`bac_find.primer3` numbers its products and includes both primers:

```text
# PRIMER3 RESULTS FOR AC074298

#                      Start  Len   Tm     GC%   Sequence

   1 PRODUCT SIZE: 218
     FORWARD PRIMER     114   20  60.08  45.00  CCGGTTTCTCTGGTTGAAAA

     REVERSE PRIMER     310   22  59.82  40.91  TCACATTCCCAAATGTAGATCG
```

The columns after the `FORWARD PRIMER` or `REVERSE PRIMER` label are `Start`,
`Len`, `Tm`, `GC%` and `Sequence`. For the first product in `bac_find.primer3`,
Start is 114, Len 20, Tm 60.08, GC% 45.00 and the sequence is the 20-base
`CCGGTTTCTCTGGTTGAAAA`. The reverse primer has Start 310 and Len 22. The
`PRODUCT SIZE: 218` line equals reverse Start + reverse Len - forward Start
(310 + 22 - 114 = 218), and the five products in that file have sizes 218, 212,
219, 220 and 213 with the same calculation.

`cds_forward.primer3` has one results block and five `FORWARD PRIMER` lines,
with no reverse primers or product-size lines. `bac_find.primer3` has one
results block, five `PRODUCT SIZE` lines and five forward/reverse pairs.
`NirK.primer3` has 16 blocks headed `# EPRIMER3 RESULTS FOR NirK00001` through
`# EPRIMER3 RESULTS FOR NirK00016`, each with five `FORWARD PRIMER` lines and
no reverse or product-size lines (80 forward primer lines in all).

### Things a reader must cope with

- **The `.primer3` extension does not mean Primer3 output.** Primer3's own
  output uses Boulder IO key=value records. These files are EMBOSS `eprimer3`
  reports with `# PRIMER3 RESULTS FOR ...` or `# EPRIMER3 RESULTS FOR ...`
  headers and whitespace-separated `FORWARD PRIMER` / `REVERSE PRIMER` rows. A
  parser looking for `PRIMER_LEFT_4_SEQUENCE` (the manual's example output
  key) or other Primer3 output keys will not find them.
- **Multiple results blocks and numbered products.** `NirK.primer3` contains 16
  separate result blocks, and `bac_find.primer3` has five numbered products in
  one block. Split on the `# ... RESULTS FOR` header lines, then on blank lines
  or `PRODUCT SIZE` lines; do not assume one primer pair per file.
- **Not every block has a pair.** `cds_forward.primer3` and all 16 blocks of
  `NirK.primer3` contain only `FORWARD PRIMER` rows; there are no `REVERSE
  PRIMER` or `PRODUCT SIZE` rows in those files. A reader requiring both primers
  or a product size will fail on them.
- **Header spelling and spacing vary.** `NirK.primer3` says `EPRIMER3 RESULTS`,
  while the other two say `PRIMER3 RESULTS`; the `cds_forward.primer3` header
  ends with an extra `#` (`# PRIMER3 RESULTS FOR 26964-28647#`). The columns are
  separated by runs of spaces, not by fixed-width fields, and rows are separated
  by blank lines.
- **The template is incomplete until filled.** The `{...}` tokens in `template`
  are placeholders, and `{win_size}` appears both in `TARGET` and in
  `PRIMER_PRODUCT_SIZE_RANGE`. Reading the file as a finished Primer3 input
  would pass literal braces as sequence or numeric values.

## Sources

- [Primer3 manual](https://primer3.org/manual.html): the Primer3 input and
  output documentation, including the Boulder IO key=value format and the
  PRIMER_* and SEQUENCE_* tags.
- [EMBOSS eprimer3 documentation](https://emboss.sourceforge.net/apps/cvs/emboss/apps/eprimer3.html):
  the EMBOSS wrapper around Primer3 and examples of its report output with
  `PRODUCT SIZE`, `FORWARD PRIMER` and `REVERSE PRIMER` rows.
- [EMBL-EBI EMBOSS eprimer3 service](https://www.ebi.ac.uk/Tools/seqstats/emboss_eprimer3/):
  the web interface for the EMBOSS eprimer3 application.
- [Biopython Tests/Emboss](https://github.com/biopython/biopython/tree/master/Tests):
  the source of the three `.primer3` files.
