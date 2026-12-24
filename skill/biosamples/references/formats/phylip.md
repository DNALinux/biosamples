# PHYLIP

PHYLIP (Felsenstein, 1989) alignment format stores, for each sequence, a name
(truncated to 10 characters in classic sequential style) then the characters; the
interleaved variant wraps sequences in blocks of 10 columns; `.phyx` is the 'extended
phylip' from BioPerl that retains longer names. Nearly every phylogenetics package
(IQ-TREE, RAxML, MrBayes, PAML) reads it.

**Files here (7):**

```text
README.md                                                         9.1 KB
conglycinin.multiple.phy                                        402.6 KB
conglycinin.phy                                                   3.2 KB
horses.phy                                                        0.5 KB
interlaced.phy                                                    1.5 KB
primates.phyx                                                    16.0 KB
sequential.phy                                                    1.5 KB
```

**Where they come from:** `conglycinin.phy`, `conglycinin.multiple.phy` seeded from [Py4Bio](https://github.com/ToyokoLabs/Py4Bio/tree/main/samples); `horses.phy`, `interlaced.phy`, `sequential.phy`, `primates.phyx` from [Biopython Tests/Phylip](https://github.com/biopython/biopython/tree/master/Tests) and [Tests/ExtendedPhylip](https://github.com/biopython/biopython/tree/master/Tests).

**Reference files:** No reference/index file. Format reference: the [PHYLIP documentation](http://evolution.genetics.washington.edu/phylip/doc/).

## The format, header and sequence blocks

A PHYLIP alignment starts with a header line holding two integers: the number
of sequences and the number of alignment columns (sites). Leading and
internal whitespace vary: `    10   40` in `horses.phy`, ` 3 384` in
`interlaced.phy`, `5  635` in `conglycinin.phy`, and ` 12 898` in
`primates.phyx`. There is no format version and no separator between the
header and the data.

In the classic format the sequence name occupies exactly 10 characters, with
no delimiter after it. If the name is shorter it is padded with spaces; if it
is longer it is cut. `horses.phy` shows both, and also a space inside the
name field:

```text
    10   40
MesohippusAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
HypohippusAAACCCCCCCAAAAAAAAACAAAAAAAAAAAAAAAAAAAA
ArchaeohipCAAAAAAAAAAAAAAAACACAAAAAAAAAAAAAAAAAAAA
```

`Mesohippus` fills all 10 columns, so the first `A` is at column 11.
`Archaeohip` is a truncated 10-character name, and the sixth record in the
file is named `M. secundu` (10 characters including the space) while
`Nannipus  ` has two padding spaces. The sequences in `horses.phy` are 40
ungrouped bases per line, and the file has no final newline.

Two layouts exist for more than one line of sequence data:

- **Interleaved.** All sequences are written in the first block with their
  names, then successive blocks repeat all sequences in the same order
  without names. `interlaced.phy` puts bases in groups of 10 separated by
  spaces and indents continuation lines to the name column:

```text
 3 384
CYS1_DICDI   -----MKVIL LFVLAVFTVF VSS------- --------RG IPPEEQ---- --------SQ 
ALEU_HORVU   MAHARVLLLA LAVLATAAVA VASSSSFADS NPIRPVTDRA ASTLESAVLG ALGRTRHALR 
CATH_HUMAN   ------MWAT LPLLCAGAWL LGV------- -PVCGAAELS VNSLEK---- --------FH 
```

- **Sequential.** Each sequence is written in full before the next one
  starts. `sequential.phy` has the same three sequences, 384 columns and
  grouped spacing as `interlaced.phy`, but its lines are ordered per
  sequence, with no blank line between sequences:

```text
 3 384
CYS1_DICDI   -----MKVIL LFVLAVFTVF VSS------- --------RG IPPEEQ---- --------SQ 
             FLEFQDKFNK KY-SHEEYLE RFEIFKSNLG KIEELNLIAI NHKADTKFGV NKFADLSSDE 
             FKNYYLNNKE AIFTDDLPVA DYLDDEFINS IPTAFDWRTR G-AVTPVKNQ GQCGSCWSFS 
```

The header does not say which layout is used, and the two `.phy` files in
this folder contain the same alignment in the two layouts.

The other files show how far writers vary while keeping the same header
scheme:

- `conglycinin.phy` is interleaved with 5 sequences and 635 columns. Its
  first block has 10-character names immediately followed by 50 bases, with
  no space and no 10-column grouping. Continuation blocks have 5 lines of
  50 characters with no name and no indentation, separated by blank lines:

```text
5  635
KYP75005.1MMRARFPLLLLLGLVFLASVSVSFGIAYWERDNLVHSKCLRSCNAENDAY
KHN02730.1MMRARFPL-LLLGVVFLASVSVSFGIAYWEKQNPSHNKCLRSCNSEKDSY
BAE02726.1MMRARFPL-LLLGVVFLASVSVSFGIAYWEKQNPSHNKCLRSCNSEKDSY
NP_0013042MVRAR--VQLLLGILFLASLSVSFGIVH----------------------
XP_0174336MMRARVPLLLLLGILFLASLSVSFGIVH----------------------
```

- `conglycinin.multiple.phy` is 100 separate alignments concatenated in one
  file. Each record starts with its own `    5   635` header and has 5
  sequences of 635 columns in 60-column blocks grouped in tens; the 100
  records hold different alignment data. A reader has to loop over records
  until EOF. Its first block starts:

```text
    5   635
KYP75005.1 MMMRRFLLLL LLLLLAVVVS SSSVSSSFGI AYWWWERDDN NVSKCLLLRR CNAENYYRRH
KHN02730.1 MMMRRFLLLL LLLLLAVVVS SSSVSSSFGI AYWWWEKQQN NSNKCLLLRR CNSEKYYRRN
```

- `primates.phyx` is the extended or relaxed PHYLIP layout: its names are
  longer than 10 characters and are padded to a wider column (21 characters
  here), with a blank line between blocks. It has 12 sequences and 898
  columns, written as 50 bases per line in five groups of 10:

```text
 12 898
Tarsius_syrichta     AAGTTTCATT GGAGCCACCA CTCTTATAAT TGCCCATGGC CTCACCTCCT
Lemur_catta          AAGCTTCATA GGAGCAACCA TTCTAATAAT CGCACATGGC CTTACATCAT
Homo_sapiens         AAGCTTCACC GGCGCAGTCA TTCTCATAAT CGCCCACGGG CTTACATCCT
```

A classic parser that assumes 10-character names will misread this file;
Biopython handles it with its relaxed PHYLIP parser.

| File | Seqs | Sites | Layout | Names | Block style |
|---|---|---|---|---|---|
| `horses.phy` | 10 | 40 | one line each | 10-char, no delimiter | 40 ungrouped |
| `conglycinin.phy` | 5 | 635 | interleaved | 10-char, no delimiter | 50 ungrouped |
| `conglycinin.multiple.phy` | 5 x 100 | 635 | interleaved, 100 records | 10-char + space | 60 in tens |
| `interlaced.phy` | 3 | 384 | interleaved | 10-char + 3 spaces | 60 in tens |
| `sequential.phy` | 3 | 384 | sequential | 10-char + 3 spaces | 60 in tens |
| `primates.phyx` | 12 | 898 | interleaved, relaxed | up to 19, padded to 21 | 50 in tens |

### Things a reader must cope with

- **Two layouts, no marker.** Decide from the file (or the caller's setting)
  whether the data after the header is sequential or interleaved. The same
  header can start either; `interlaced.phy` and `sequential.phy` demonstrate
  the two encodings of one alignment. Biopython's standard PHYLIP iterator
  documents that it only handles interleaved files, not sequential ones.
- **Fixed-width names can contain spaces.** In classic files the name is the
  first 10 columns, not the first whitespace-delimited token: `M. secundu` in
  `horses.phy` would split wrongly on whitespace, and `Nannipus  ` is padded.
  Conversely, `primates.phyx` uses longer names padded to 21 characters, so
  the 10-column rule breaks it.
- **Names are truncated in these files.** `Archaeohip`, `Merychippu`,
  `Neohippari` in `horses.phy` and `NP_0013042`, `XP_0174336` in the
  conglycinin files are cut at 10 characters. Do not compare them against
  full identifiers from another source.
- **Spaces inside sequences.** Most files group bases or residues in tens
  with spaces (and sometimes trailing spaces); strip whitespace before
  counting sites. `conglycinin.phy` has no grouping spaces, while
  `interlaced.phy` has a trailing space on most lines.
- **Continuation lines may or may not be indented.** Names appear only in
  the first block in the interleaved files. `interlaced.phy` and
  `primates.phyx` indent continuation lines by 13 and 21 spaces, but
  `conglycinin.phy` starts them at column 1; use the sequence order, not
  leading whitespace, to tell which sequence a line belongs to.
- **Trailing whitespace and missing newlines.** `horses.phy` has no final
  newline, and several `interlaced.phy`/`sequential.phy` lines end with a
  space. Read lines robustly and split on the header only at the beginning.
- **Multiple alignments in one file.** `conglycinin.multiple.phy` is not one
  5-sequence alignment: it is 100 alignments with a repeated header every
  67 lines (68 for the final record). A parser must reset at each header
  line rather than expecting a single header per file.
- **DNA and protein share the format.** `horses.phy` and `primates.phyx`
  contain DNA (`A C G T`); `interlaced.phy`, `sequential.phy` and the
  conglycinin files contain amino acids. Gaps are `-` in all of them.

## Sources

- [PHYLIP documentation](http://evolution.genetics.washington.edu/phylip/doc/):
  the official PHYLIP manual and format descriptions.
- [Biopython `Bio.AlignIO.PhylipIO` documentation](https://biopython.org/docs/latest/api/Bio.AlignIO.PhylipIO.html):
  classic sequential/interleaved PHYLIP parsing and the relaxed variant.
- [EMBOSS Sequence Formats, PHYLIP](https://emboss.sourceforge.net/docs/themes/SequenceFormats.html):
  the interleaved and non-interleaved PHYLIP format entries.
- [PHYLIP, Wikipedia](https://en.wikipedia.org/wiki/PHYLIP): overview of the
  package and the classic 10-character name limit.
