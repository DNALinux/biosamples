# FASTA

FASTA is the most widely used sequence exchange format in biology: one or more
records, each starting with a `>` header line (identifier plus free description) followed
by the sequence. It appeared with the 1985 FASTA search program of Bill Pearson and David
Lipman, which in turn borrowed the record style from William Fitch's earlier
"Pearson-WRF" files. Almost every tool touches it: BLAST, EMBOSS, samtools (as reference
genome), HMMER, Clustal, MUSCLE, PyMOL (sequences extracted from structures), the Bio*
toolkits and countless others. Inside this folder you find nucleotide, protein, CDS and
feature-flavoured variants: wrapped and unwrapped protein alignments, single- vs
multi-record files, lowercase-masked genomic regions, whole-genome and whole-transcriptome
dumps (TAIR10), a PDB-derived protein database (`pdbaa`), and the UniVec vector-sequence
library used for contamination screening.

**Files here (39):**

```text
3seqs.fas                                                         0.2 KB
NC_005816.faa                                                     2.9 KB
NC_005816.ffn                                                     6.7 KB
NC_005816.fna                                                     9.6 KB
Q5R5X8.fas                                                        0.5 KB
README.md                                                        11.0 KB
TAIR10_cds_20101214_updated                                     47.16 MB
TAIR10_seq_20101214_updated                                       0.1 KB
bioinfo/seqs/15721870.fasta                                       8.0 KB
bioinfo/seqs/218744616.fasta                                      7.6 KB
bioinfo/seqs/2623545.fasta                                        4.1 KB
bioinfo/seqs/4586830.fasta                                        7.6 KB
bioinfo/seqs/513419.fasta                                         0.2 KB
bioinfo/seqs/513710.fasta                                         0.1 KB
bioinfo/seqs/513717.fasta                                         0.1 KB
bioinfo/seqs/513718.fasta                                         0.1 KB
bioinfo/seqs/513719.fasta                                         0.1 KB
bioinfo/seqs/63108399.fasta                                       3.4 KB
bioinfo/seqs/6598312.fasta                                        4.1 KB
bioinfo/seqs/7415878.fasta                                        3.3 KB
bioinfo/seqs/7638455.fasta                                        3.4 KB
c1.fa                                                             0.0 KB
c1.fa.fai                                                         0.0 KB
cas9align.fasta                                                  11.3 KB
conglycinin.fasta                                                 3.0 KB
ex1.fa                                                            3.1 KB
example.fasta                                                     0.1 KB
fasta22.fas                                                       0.4 KB
hsc1.fasta                                                       57.1 KB
input4align.fasta                                                 1.1 KB
pdbaa.fasta                                                      10.6 KB
prot.fas                                                          0.7 KB
sampleX.fas                                                       0.3 KB
seqA.fas                                                          0.1 KB
t3.fasta                                                          0.4 KB
t3beta.fasta                                                      1.1 KB
vectorssmall.fasta                                               42.0 KB
xx.fa                                                             0.1 KB
xx.fa.fai                                                         0.0 KB
```

**Where they come from:** Seeded from [ToyokoLabs/Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples) (`samples/`); the NCBI accession files under `bioinfo/seqs/` come from the same repository. `ex1.fa`, `xx.fa`, `c1.fa`, `NC_005816.*` and `example.fasta` were added from [Biopython Tests](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No index or companion files included; UniVec_Core (in `blastdb/`) is the companion vector-sequence reference for screening. Formal description: the NCBI BLAST manual's FASTA section.

## The format, record by record

A FASTA file is one or more records written back to back. A record is a header
line that starts with `>` followed by one or more sequence lines. There is no
end-of-record marker: the next `>` (or the end of the file) starts the next
record. This is all of `example.fasta`:

```text
>EAS54_6_R1_2_1_413_324
CCCTTCTTGTCTTCAGCGTTTCTCC
>EAS54_6_R1_2_1_540_792
TTGGCAGGCCAAGGCCGATGGATCA
>EAS54_6_R1_2_1_443_348
GTTGCTTCTGGCGTGGGTGGGGGGG
```

**The header line.** It starts with `>`. By common convention the sequence
identifier is the text up to the first space, and the rest of the line is a free
description. The files show several header styles:

```text
>O00626|HUMAN Small inducible cytokine A22.
>sp|Q8RW96|2A5G_ARATH Serine/threonine protein phosphatase 2A 59 kDa regulatory subunit B' gamma isoform OS=Arabidopsis thaliana GN=B'GAMMA PE=1 SV=2
>gi|45478711|ref|NC_005816.1| Yersinia pestis biovar Microtus str. 91001 plasmid pPCP1, complete sequence
>ref|NC_005816.1|:87-1109 putative transposase [Yersinia pestis biovar Microtus str. 91001]
```

- `seqA.fas` uses pipes to pack a protein accession and species.
- `prot.fas` uses a UniProt-style header with `OS=`, `GN=`, `PE=` and `SV=`
  fields.
- `NC_005816.fna` uses the NCBI `gi|` style, and `NC_005816.ffn` encodes a
  location in the identifier (`:87-1109`).
- `Q5R5X8.fas` (`>Q5R5X8|CAP2_PONPY CAP 2 - Pongo pygmaeus (Orangutan).`) and
  `TAIR10_cds_20101214_updated` use their own pipe and description layouts.

**The sequence lines.** They hold letters only: `A C G T N` for nucleotides
(`-` in the alignments), or the 20 standard amino acids for proteins. Line width
varies widely:

| Files | Records | Sequence line width |
|---|---|---|
| `example.fasta`, `seqA.fas`, `t3.fasta` | 3, 1, 1 | unwrapped (25, 93, 369 columns) |
| `Q5R5X8.fas`, `prot.fas`, `ex1.fa`, `cas9align.fasta` | 1, 1, 2, 8 | 60 |
| `NC_005816.faa`, `.ffn`, `.fna`, `hsc1.fasta`, `vectorssmall.fasta` | 10, 10, 1, 1, 13 | 70 |
| `pdbaa.fasta`, `TAIR10_cds_20101214_updated` | 22, 35386 | 80 |

`cas9align.fasta` is a protein alignment: record `>J7M7J1` contains a gap run,
`...SGV---EDRFNASLGTYHDL...`. `sampleX.fas` is a single nucleotide record wrapped
at 70 columns. `t3beta.fasta` wraps one record at 70 columns and ends with a
short 6-base line.

`TAIR10_cds_20101214_updated` is the largest real sequence file here: 35386
coding-sequence records on 597183 lines, mostly wrapped at 80 columns. Its
headers carry the gene model, annotation, chromosome range and strand:

```text
>AT1G51370.2 | Symbols:  | F-box/RNI-like/FBD-like domains-containing protein | chr1:19045615-19046748 FORWARD LENGTH=1041
>AT1G44020.1 | Symbols:  | Cysteine/Histidine-rich C1 domain family protein | chr1:16716692-16718656 REVERSE LENGTH=1734
```

`NC_005816.fna`, `.ffn` and `.faa` show the three nucleotide/protein flavours
for one plasmid: the genome record, its ten CDS records and the corresponding
ten protein records. The 9609 bp sequence of `NC_005816.fna` is also the
sequence of `genbank/NC_005816.gb` and `embl/AE017046.embl`.

`vectorssmall.fasta` (13 records, 70-column wrapping) holds the same 13 vector
sequences as the 13 single-record files in `bioinfo/seqs/` (wrapped at 60
columns). `bioinfo/seqs/513710.fasta`, for example, is 64 bases and has the
header `>gi|513710|emb|A14164.1| vectorette unit 5`; its last base is `N`.

### Indexes and non-sequence files

`c1.fa.fai` and `xx.fa.fai` are not FASTA records. They are samtools faidx
indexes with five tab-separated columns: sequence name, sequence length, byte
offset of the first base, bases per line, and bytes per line. In `xx.fa.fai`:

```text
xx	20	4	20	21
yy	20	29	20	21
zz	30	54	30	31
```

The first record starts at byte 4 (after `>xx\n`); its 20 bases plus newline
take 21 bytes; `zz` has 30 bases on one line, so its line width is 31. Both
`xx.fa` and `c1.fa` are unwrapped single-line records, which is the layout the
index describes.

`TAIR10_seq_20101214_updated` is a 134-byte Git LFS pointer, not a FASTA file:
its text starts `version https://git-lfs.github.com/spec/v1` and names a
101193932-byte object. No sequence can be read from the file as checked in.

### Things a reader must cope with

- **Wrapping.** The same format uses 60, 70 and 80 columns, and some files are
  unwrapped (`t3.fasta` has a single 369-base line). A parser must concatenate
  sequence lines until the next `>` or end of file; it must not rely on line
  count or fixed width. `vectorssmall.fasta` and `bioinfo/seqs/` show the same
  sequences wrapped differently (70 versus 60 columns).
- **Empty records and blank lines.** `fasta22.fas` has two headers with no
  sequence (`>SSR91 [ssr]` and `>SSR92 [ssr]  : Tomato-EXPEN 2000 map, chr 1`),
  and `xx.fa` ends with a blank line after its last record. A parser should
  accept a header with zero sequence lines and should not treat a blank line as
  sequence data.
- **Whitespace after `>`.** `sampleX.fas` begins `> sample X`, `t3.fasta`
  begins `> secu3 ` (trailing space), and `t3beta.fasta` begins `> T15D22
  sequence`. Taking "everything up to the first space" as the identifier gives an
  empty identifier unless the header is trimmed first.
- **Header control characters and long lines.** `pdbaa.fasta` has 22 records
  wrapped at 80 columns, but several headers contain literal ASCII 0x01
  (`\x01`) bytes between PDB chain descriptions, for example
  `>5XBY_A ... (end-to-end Fusion)\x015XBY_B Chain B, ...`, and one header is
  360 characters long. Header parsing that assumes one printable chain per line
  will see a single compound header.
- **`.fai` files are derived.** They are not FASTA and can go stale if the FASTA
  changes; no wrapped FASTA file here ships a `.fai`, and the two `.fai` files
  describe single-line records only.
- **Case.** Every sequence letter in this folder is uppercase. The sequences
  are not lowercase (soft) masked.
- **Redundant copies.** `vectorssmall.fasta` and the 13 files under
  `bioinfo/seqs/` contain the same 13 accessions with identical sequences, so
  counting both double-counts the vectors.

## Sources

- [NCBI BLAST: FASTA format description](https://www.ncbi.nlm.nih.gov/BLAST/fasta.shtml):
  the header description line and the sequence-line layout.
- [FASTA format, Wikipedia](https://en.wikipedia.org/wiki/FASTA_format):
  the `>` header convention, identifier and description, and the sequence and
  comment conventions.
- [EMBOSS sequence formats](https://emboss.sourceforge.net/docs/themes/SequenceFormats.html):
  FASTA record layout and sequence alphabet conventions.
- [Biopython `Bio.SeqIO` documentation](https://biopython.org/docs/latest/api/Bio.SeqIO.html):
  the `fasta` parser and FASTA reading behaviour.
- [samtools faidx documentation](https://www.htslib.org/doc/faidx.html): the
  `.fai` index columns (name, length, offset, line bases, line width).
