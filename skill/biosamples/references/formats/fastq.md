# FASTQ

FASTQ stores a nucleotide sequence together with per-base Phred quality scores in a
four-line record (`@` header, sequence, `+` header repeat, qualities). It grew out of
Sanger-institute assembly pipelines in the late 1990s and became the universal output
format of high-throughput sequencing instruments (Illumina, SOLiD…). The variants matter:
Sanger encoding (Phred+33, ASCII offset 33) is the modern standard, while early Illumina
pipelines shipped Phred+64 and older Solexa data used Solexa+64. Almost every sequencing
tool reads it: cutadapt, fastp, BWA, bowtie2, STAR, FastQC, MultiQC, the Bio* libraries.
This folder contains examples in several encodings and styles — Sanger, Solexa, faked
Illumina, wrapped multi-line qualities, and gzip/bgzip-compressed files.

**Files here (12):**

```text
1_control_18S_2019_minq7.fastq.gz                                4.31 MB
1_control_trnL_2019_minq7.fastq                                  2.55 MB
README.md                                                         8.1 KB
example.fastq                                                     0.2 KB
example.fastq.bgz                                                 0.2 KB
example.fastq.gz                                                  0.1 KB
illumina_faked.fastq                                              0.1 KB
misc_dna_original_sanger.fastq                                    0.7 KB
sanger_93.fastq                                                   0.2 KB
solexa_example.fastq                                              0.6 KB
tricky.fastq                                                      0.4 KB
wrapping_as_illumina.fastq                                        0.9 KB
```

**Where they come from:** From [Biopython Tests/Quality](https://github.com/biopython/biopython/tree/master/Tests/Quality) plus the two FASTQ files seeded from [ToyokoLabs/Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples).

**Reference files:** No standards body controls FASTQ. The original description is the FASTQ page of the MAQ manual, written up with the variants in Cock et al. (2010) (see [Sources](#sources) below). `example.fastq.gz`/`.bgz` are the same records, gzip- and BGZF-compressed.

## The format, line by line

Each read is a block of four lines. This is the first read of `example.fastq`,
which is short enough to show whole. It is also the example record of the
original FASTQ description in the MAQ manual:

```text
@EAS54_6_R1_2_1_413_324
CCCTTCTTGTCTTCAGCGTTTCTCC
+
;;3;;;;;;;;;;;;7;;;;;;;88
```

**Line 1 is the header.** It starts with `@` and holds the read's identifier.
The MAQ description allows the letters, digits and the characters `_ . : -` in
the name, and treats the name as a label: it gives no meaning to its parts. So
the name above identifies the read, but the sources listed below do not say
what each part of `EAS54_6_R1_2_1_413_324` stands for. A space and a free-text
description may follow the name, as in `wrapping_as_illumina.fastq`
(`@SRR014849.50939 EIXKN4201BA2EC length=135`).

**Line 2 is the sequence.** It holds the read itself, as letters: 25 bases in
this record.

**Line 3 is the separator.** It starts with `+` and marks the end of the
sequence. The read name may optionally be repeated after the `+`. If it is
repeated, it must be identical to the name on line 1. `tricky.fastq` shows both
forms: `+071113_EAS56_0053:1:1:998:236` in one read and a bare `+` in the next.

**Line 4 is the quality.** It holds one character per base of line 2, so the two
lines must have the same length (25 characters here). Each character encodes
the Phred quality score Q of that base, where Q = −10 log10 p and p is the
probability that the base call is wrong. To store Q as printable text, 33 is
added to it and the result is written as the matching ASCII character. To read
it back, take the character's ASCII code and subtract 33.

| Character | ASCII code | Q = code − 33 | Error probability p = 10^(−Q/10) |
|---|---|---|---|
| `;` | 59 | 26 | about 0.0025 (1 in 400) |
| `3` | 51 | 18 | about 0.016 (1 in 63) |
| `7` | 55 | 22 | about 0.0063 (1 in 160) |
| `8` | 56 | 23 | about 0.005 (1 in 200) |

Read left to right, line 4 says that the third base has Q 18, the sixteenth has
Q 22 and the last two have Q 23. Every other base has Q 26. A higher score
means a more confident base call.

### The three encodings

The quality line is the part of FASTQ that is not universal. Three encodings
differ only in the number added to the score:

| Encoding | Used by | Offset | ASCII range | Scores |
|---|---|---|---|---|
| Sanger (Phred+33) | Sanger, Illumina from pipeline version 1.8, most current tools | 33 | 33 to 126 | Phred 0 to 93 |
| Solexa (Solexa+64) | Solexa and early Illumina data | 64 | 59 to 126 | Solexa −5 to 62 |
| Illumina 1.3 to 1.7 (Phred+64) | Illumina before version 1.8 | 64 | 64 to 126 | Phred 0 to 62 |

The Solexa score is not a Phred score. It is −10 log10 (p / (1 − p)), the odds
rather than the probability of an error, so it can be negative. At high scores
the two scales give nearly the same number.

The characters alone do not always tell the encoding apart, so a reader has to
be told which one a file uses. The files in this folder show the cases:

- `example.fastq` uses letters and digits only (`;`, `3`, `7`, `8` in the record
  above). Biopython's documentation reads this file with its Sanger parser,
  and Phred+33 is the reading in which those characters decode to positive
  scores.
- `sanger_93.fastq` states in its own header that it holds Phred qualities from
  93 to 0 inclusive, and its quality line runs from `~` (ASCII 126) down to `!`
  (ASCII 33).
- `solexa_example.fastq` is read with Biopython's Solexa parser (`fastq-solexa`)
  in the Biopython documentation.
- `illumina_faked.fastq` is read with Biopython's `fastq-illumina` parser there.
  Its header says it holds Phred qualities from 40 to 0 inclusive, stored with
  offset 64.

### Things a reader must cope with

- **Wrapped lines.** Sequence and quality may be split over several lines. The
  fourth read in `tricky.fastq` has its sequence on two lines and its quality on
  two. Cock et al. recommend writing one line each for sequence and quality,
  and the other files here do that.
- **`@` and `+` inside the data.** `tricky.fastq` was, per the Biopython
  documentation, edited to show the awkward cases the format allows. The
  quality of its second read starts with `@`
  (`@IIIIIIIIIIIIIIICDIIIII<%<6&-*).(*%+`), and the second quality line of its
  last read starts with `@` (`@-7.%<&+/$/%4(++(%`). A reader that takes every
  line beginning with `@` as a header will break those records. The length of
  the sequence decides where the quality ends.

## Sources

- [MAQ manual, FASTQ Format page](https://maq.sourceforge.net/fastq.shtml): the
  four-line structure, the allowed characters in a name, the rule for the `+`
  line, the equal-length rule, the Phred-to-character conversion and the
  example record shown above.
- [Cock et al. (2010), The Sanger FASTQ file format for sequences with quality
  scores, and the Solexa/Illumina FASTQ variants, Nucleic Acids Research 38:1767](https://pmc.ncbi.nlm.nih.gov/articles/PMC2847217/):
  the three variants with their ASCII ranges and offsets, the Solexa versus
  Phred score, and the recommendation against wrapping.
- [SAM Format Specification, subsection "Terminologies and Concepts"](https://samtools.github.io/hts-specs/SAMv1.pdf):
  the definition of the Phred scale and the statement that a base quality is
  stored as ASCII of Phred quality + 33.
- [Biopython `Bio.SeqIO.QualityIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.QualityIO.html):
  reading `example.fastq` as Sanger FASTQ, the parsers used with the Solexa and
  Illumina 1.3+ files, the formulas for Phred and Solexa scores, and the note
  that the variant cannot be detected reliably from the file. It also states
  that Illumina instruments write Sanger encoding from CASAVA 1.8.
- [FASTQ format, Wikipedia](https://en.wikipedia.org/wiki/FASTQ_format): the
  definition of the four fields (including the optional description after the
  name), the Illumina read name conventions (`@EAS139:136:FC706VJ:2:2104:15343:197393 1:Y:18:ATCACG`
  for Casava 1.8 and later) and the NCBI SRA style of name.
