# NBRF/PIR

PIR (Protein Information Resource / NBRF) is an early sequence database format
(1980s, Atlas of Protein Sequence and Structure): `>` (or `>P1;` for aligned) headers
with two description lines then the sequence. Used by Bio.SeqIO, old alignment pipelines,
MUSCLE's `-in msf/pir` readers.

**Files here (4):**

```text
DMA_nuc.pir                                                       2.4 KB
DMB_prot.pir                                                      1.4 KB
README.md                                                         5.7 KB
clustalw.pir                                                      5.1 KB
```

**Where they come from:** `DMA_nuc.pir`, `DMB_prot.pir`, `clustalw.pir` from [Biopython Tests/NBRF](https://github.com/biopython/biopython/tree/master/Tests/NBRF).

**Reference files:** Format reference: PIR documentation (Atlas appendix) and BioPython's NBRF chapter.

## The format, record by record

A PIR record starts with a `>` header containing a two-letter sequence type,
a semicolon, and an identifier: `>XX;identifier`. Biopython's parser
recognises these types:

| Code | Meaning | Code | Meaning |
|---|---|---|---|
| `P1` | protein, complete | `F1` | protein, fragment |
| `D1` | DNA | `DL` | DNA, linear |
| `DC` | DNA, circular | `RL` | RNA, linear |
| `RC` | RNA, circular | `N3` | tRNA |
| `N1` | other functional RNA | `XX` | unknown |

After the header comes one description line, then sequence lines ending
with `*`. `DMA_nuc.pir` uses `DL` for DNA:

```text
>DL;HLA:HLA00485
HLA:HLA00485 DMA*0101, 786 bases, 8F531764 checksum.
 ATGGGTCATG AACAGAACCA AGGAGCTGCG CTGCTACAGA TGTTACCACT
 TCTGTGGCTG CTACCCCACT CCTGGGCCGT CCCTGAAGCT CCTACTCCAA
```

It has four records with identifiers `HLA:HLA00485` to `HLA:HLA00488`
and lengths 786, 564, 279 and 279 bases. Sequence lines carry a leading
space and groups of ten bases separated by spaces; full lines are 55
characters wide, and the last line of each record is shorter and ends in
`*`. The first record ends:

```text
 ATCATCTACT TCCGGAAGCC TTGCTCAGGT GACTGA*
```

`DMB_prot.pir` uses `P1`:

```text
>P1;HLA:HLA00489
HLA:HLA00489 DMB*0101, 263 bases, 7419983E checksum.
 MITFLPLLLG LSLGCTGAGG FVAHVESTCL LDDAGTPKDF TYCISFNKDL
 LTCWDPEENK MAPCEFGVLN SLANVLSQHL NQKDTLMQRL RNGLQNCATH
```

It has six records, with identifiers `HLA:HLA00489` to `HLA:HLA00493` and
`HLA:HLA01083`, and sequence lengths 263, 94, 94, 80, 175 and 188.
The sequences are amino acids (`MITFLPLLLG...`), even though each
description line says `bases`; the `P1` header and the letters show they are
protein.

`clustalw.pir` is a two-sequence alignment. Its identifiers are
`804Angiostrongylus_cantonensis` and `815Parelaphostrongylus_odocoil`, and
the description line is empty:

```text
>DL;804Angiostrongylus_cantonensis

--------------------------------------------------
----------------------------------ATT-AAGCCATG-CA-
T-GAG-GA--GTTC-A--GC------TT--TA-A----G-T-GA--AA-C
```

Each record has 50 lines of 50 columns, then one line of 27 columns,
for 2527 alignment columns, followed by `*` on a line of its own. The
first record ends:

```text
AG-TTC-AATC-G-CAATG-G--CTTGAACCGGGTAAAAGTCGT-AACAA
GGTATCTG------------------------------------------
---------------------------
*
```

The alignment uses `-` gaps; the two sequences have 1691 and 1682 residues
in 2527 columns. The second record begins at line 55 with
`>DL;815Parelaphostrongylus_odocoil`.

### Things a reader must cope with

- **One description line, not two.** The intro above says two description
  lines. These files, and Biopython's parser, have one description line
  between the header and the sequence; in `clustalw.pir` that line is
  empty.
- **Terminator placement.** Every record must end with `*`, including
  nucleotide records; it is a format terminator, not a stop codon. In
  `DMA_nuc.pir` and `DMB_prot.pir` it is attached to the last sequence
  line (`...GACTGA*`); in `clustalw.pir` it is alone on the next line.
  Strip spaces and join all sequence lines until the next `>` or EOF before
  checking the final `*`.
- **Spaces and wrapping.** `DMA_nuc.pir` and `DMB_prot.pir` indent each
  sequence line and group residues in tens with spaces; `clustalw.pir` has
  no spaces and uses 50-column lines (the last line is 27 columns). Biopython
  removes spaces and joins lines. Preserve `-` gaps when reading an
  alignment.
- **Description text can mislead.** Every description in `DMB_prot.pir`
  says `bases`, but the sequences are protein and the header code is `P1`.
  Trust the sequence type code and letters, not the prose.
- **Alignment columns versus residues.** `clustalw.pir` has 2527 columns
  when gaps are counted, but 1691 and 1682 ungapped residues; the
  descriptions do not state lengths at all.
- **Gaps only in alignment files.** `DMA_nuc.pir` and `DMB_prot.pir`
  contain no `-` characters; `clustalw.pir` uses `-` for alignment gaps.
  Do not treat `-` as missing data outside an alignment.
- **Identifiers and headers.** The identifier is the text after `>XX;`,
  preserving colons (`HLA:HLA00485`) and underscores
  (`804Angiostrongylus_cantonensis`); the organism name is embedded in the
  identifier in `clustalw.pir`. A `>` at the start of a line begins the
  next record.

## Sources

- [Biopython `Bio.SeqIO.PirIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.PirIO.html)
  and [source](https://github.com/biopython/biopython/blob/master/Bio/SeqIO/PirIO.py):
  the type-code table, one-line description, space removal, the required
  `*` terminator and the note that `*` is not a stop codon.
- [Biopython Tests/NBRF](https://github.com/biopython/biopython/tree/master/Tests/NBRF):
  the three files documented here.
- [Protein Information Resource, Wikipedia](https://en.wikipedia.org/wiki/Protein_Information_Resource):
  background on the PIR/NBRF sequence database.
