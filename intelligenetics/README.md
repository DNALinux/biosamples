# IntelliGenetics / MASE

IntelliGenetics (IG) is the 1980s commercial sequence package's text format; the
MASE extension adds per-line annotation columns to mark secondary structure and conserved
positions. Read by Bio.SeqIO's IG reader and legacy alignment viewers.

**Files here (2):**

```text
README.md                                                         5.0 KB
VIF_mase-pro.txt                                                  5.3 KB
```

**Where they come from:** `VIF_mase-pro.txt` from [Biopython Tests/IntelliGenetics](https://github.com/biopython/biopython/tree/master/Tests/IntelliGenetics).

**Reference files:** Format reference: the IntelliGenetics/MASE appendix in Biopython's docs.

## The format, record by record

`VIF_mase-pro.txt` is a multiple sequence alignment in IntelliGenetics text
style. It starts with two file-level comment lines beginning `;;`, then each
sequence is preceded by comment lines beginning `;`, followed by a title line
and the aligned sequence in wrapped lines:

```text
;; Modified by hlu on Wed Nov  6 15:43:55 1996
;; Modified by adf on Sun Oct 27 16:38:09 1996
; LOCUS	most-likely
;
most-likely
MEN--RW-QVMIVWQVDRMRIRTWKSLVKHHMYRSKKA-KGWFYRHHYES-WAPWTSSEVHIPL--GDAH
LVITTYWGLHTGERGWHLGQGVSIEWR--KK---R---YSTQVDPDLADQLIHLYYFDCFSESAIRRAIL
GEIVLPRCEY-QAGH-----NKVGSLQYLALTAVL--I---RPKRENTKIKPPLPS--------------
-----------VR----KL-TEDSRWNKQRG------------------------------SEPQKTKGH
R-G--SH-TMN-----GH
; LOCUS	U455
;
U455
MEN--RW-QVMIVWQVDRMKIRTWNSLVKHHMYVSKKA-QGWFYRHHYES-RHSRVSSEVHIPL--GEAR
```

A record consists of one or more `;` comment lines (here `; LOCUS` plus a bare
`;`), a non-comment title line (`most-likely`, `U455`, `HXB2R`, ...), and sequence
lines until the next `;` or end of file. The file has 16 records:

```text
most-likely, U455, HXB2R, ELI, MVP5180, AD_MAL, CPZGAB, CPZANT,
ROD, EHOA, MM251, STM, AGM3, AGM677, SAB1C, SYK
```

Every sequence is 298 alignment columns long including gaps, written as four
70-character lines plus a final line of 18 characters. The gap character is
`-`; the sequences contain the 20 amino-acid letters plus `X` (for example in
the `SAB1C` record). Records follow one another immediately, with no blank line
between the last sequence line of one record and the next `; LOCUS` line.
The file uses CRLF line endings (132 CRLF pairs) and ends with two blank CRLF
lines after the last sequence.

This sample is plain IntelliGenetics multiple alignment: the MASE annotation
lines that mark secondary structure or conserved columns do not occur here.
The only `;` lines are comments, and all remaining non-title lines are sequence
data.

### Things a reader must cope with

- **`; LOCUS` is a comment, not the sequence identifier.** The name used for the
  record is the standalone title line after the comment block (`most-likely`,
  `U455`, ...), not the text after `LOCUS` on the semicolon line. Biopython's
  `IgIO` reader collects `;` lines into a comment string and uses the title line
  as `id` and `name`.
- **Two levels of comments.** File header lines start with two semicolons `;;`
  and are ignored; record comments start with one `;` and are stored per record.
  The parser accepts both `; ...` and `;...`, and this file has both a bare `;`
  and `; LOCUS\tname`.
- **Records are not separated by blank lines.** The next record starts with the
  next `;` line directly after the previous sequence. A blank line is not a
  record terminator; the semicolon comment is.
- **Sequence lines wrap at 70 columns, not 60 or 80.** Each of the 16
  sequences has four 70-character lines and one 18-character line, for 298
  columns total. Remove trailing whitespace and internal spaces per Biopython's
  reader, then concatenate sequence lines until the next `;`.
- **CRLF and trailing blank lines.** The file uses `\r\n` on every line and ends
  with two empty lines. Open in text mode with universal newlines or strip
  `\r` before checking line contents.
- **Gaps and ambiguity letters are part of the sequence.** The aligned rows
  contain many `-` characters and at least one `X`; they are alignment columns,
  not formatting. All sequences have equal length (298) after concatenation.
- **No MASE annotation lines in this file.** Do not infer the annotation syntax
  from `VIF_mase-pro.txt`; it contains only comments, titles and sequence lines.
- **Optional terminator.** Biopython's reader strips a trailing digit `1` at the
  end of a sequence and treats a `1` anywhere else as an error. This file has
  no digits in its sequences, so that rule does not trigger here.

## Sources

- [Biopython `IgIO.py` source](https://github.com/biopython/biopython/blob/master/Bio/SeqIO/IgIO.py):
  the `ig` (IntelliGenetics or MASE) reader, including comment handling, the
  optional `1` terminator and title-as-id behavior.
- [Biopython SeqIO documentation](https://biopython.org/wiki/SeqIO): the SeqIO
  interface and supported sequence formats.
- [Biopython Tests/IntelliGenetics](https://github.com/biopython/biopython/tree/master/Tests/IntelliGenetics):
  the directory containing `VIF_mase-pro.txt`.
