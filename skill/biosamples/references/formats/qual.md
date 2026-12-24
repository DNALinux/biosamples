# PHRED quality

.qual (Ewing & Green 1998) is one Phred quality value in ASCII decimal per line,
matched line-for-line to a FASTA counterpart — the pre-FASTQ way to carry base-calling
quality. Used by phred/phrap/consed and Bio.SeqIO.

**Files here (2):**

```text
README.md                                                         4.1 KB
example.qual                                                      0.3 KB
```

**Where they come from:** `example.qual` from [Biopython Tests/Quality](https://github.com/biopython/biopython/tree/master/Tests/Quality) (its FASTA companion lives in `fasta/`).

**Reference files:** `fasta/example.fasta` is the sequence half of this record pair; format described in the Phred/Phrap documentation.

## The format, record by record

A QUAL file is FASTA-like: each record starts with `>` and a name, followed
by whitespace-separated decimal integers, one per base of the matching FASTA
sequence. The first record of `example.qual` is:

```text
>EAS54_6_R1_2_1_413_324
26 26 18 26 26 26 26 26 26 26 26 26 26 26 26 22 26 26 26 26
26 26 26 23 23
```

There are 25 values, so the matching sequence should be 25 bases long. The
other two records in the file have the same shape:

| Name | Values | First line | Second line |
|---|---|---|---|
| `EAS54_6_R1_2_1_413_324` | 25 | 20 values | 5 values |
| `EAS54_6_R1_2_1_540_792` | 25 | 20 values | 5 values |
| `EAS54_6_R1_2_1_443_348` | 25 | 20 values | 5 values |

The values are the Phred scores themselves, written in decimal, not ASCII
characters with an offset. The first record decodes to Q values 26, 26, 18,
26, ..., 22, 26, 26, 26, 23, 23; the minimum and maximum ranges in the three
records are 18 to 26, 12 to 26, and 13 to 26. Q is the same Phred scale used
by FASTQ, where Q = -10 log10 p and p is the error probability. The same
three records appear in `fastq/example.fastq` and `fasta/example.fasta`:
there the first record has sequence `CCCTTCTTGTCTTCAGCGTTTCTCC` and FASTQ
quality line `;;3;;;;;;;;;;;;7;;;;;;;88`. Those quality characters are the
same numbers with offset 33 added (`;` is 59, 59 - 33 = 26; `3` is 51,
51 - 33 = 18; `7` is 55, 55 - 33 = 22; `8` is 56, 56 - 33 = 23), which is
explained in [fastq/README.md](../fastq/README.md).

The line breaks in a QUAL record are arbitrary whitespace. `example.qual`
puts 20 values on the first line and 5 on the second for each record; the
count of values, not the number of lines, matches the sequence length. A
record ends at the next `>` header or at end of file.

### Things a reader must cope with

- **No sequence in the file.** QUAL carries only names and scores. To know
  which score belongs to which base or to rebuild FASTQ, join it to the
  matching FASTA by record name and order. `fasta/example.fasta` has the same
  three names in the same order as `example.qual`, with 25 bases each.
- **Numbers, not ASCII quality strings.** Unlike FASTQ, there is no +33 (or
  +64) offset to subtract. The token `26` means Q 26; do not treat the two
  characters `2` and `6` as two quality characters.
- **Arbitrary wrapping and whitespace.** Values may be split over any
  number of lines and separated by spaces, tabs or newlines. Parse tokens
  until the next `>` or EOF; do not assume 20 values per line or one line
  per record.
- **Count checks.** A record must have one value per base of its FASTA
  partner. All three records here have 25 values and match the 25-base
  sequences in `fasta/example.fasta`.
- **Headers look like FASTA headers.** The name line begins with `>`; a
  record with no values after its header would be malformed, but the header
  itself is not a sequence line.

## Sources

- [Biopython `Bio.SeqIO.QualityIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.QualityIO.html):
  the FASTQ and QUAL formats, Phred quality scores, and reading and writing
  quality data.
- [Phred, Phrap and Consed documentation](http://www.phrap.org/phredphrap/phred.html):
  Phred quality scores and the Phred/Phrap file formats.
- Ewing & Green (1998), Base-calling of automated sequencer traces using
  phred. II. Error probabilities, cited on the Phred page: the origin of the
  Phred quality score.
