# NEXUS

NEXUS (Maddison, Swofford & Maddison 1997) is the phylogenetics 'swiss-army' block
format: TAXA, CHARACTERS, TREES, PAUP/MRBAYES command blocks, charset/set declarations
(codon positions). Input/output of PAUP*, MrBayes, Mesquite, BEAST and RAxML's
constraint handling.

**Files here (4):**

```text
README.md                                                         8.7 KB
codonposset.nex                                                   0.6 KB
test_Nexus_input.nex                                              3.5 KB
vSysLab_Ganaspidium_multistate.nex                                3.8 KB
```

**Where they come from:** `test_Nexus_input.nex`, `codonposset.nex`, `vSysLab_Ganaspidium_multistate.nex` from [Biopython Tests/Nexus](https://github.com/biopython/biopython/tree/master/Tests/Nexus).

**Reference files:** Formal paper: Maddison et al. 1997, Syst. Biol. 46:590-621.

## The format, block by block

A NEXUS file starts with `#NEXUS` and is divided into blocks. Each block is
`BEGIN name;` followed by commands and `END;`. Commands end in semicolons,
`[...]` marks comments, keywords are case-insensitive, and a block name the
reader does not know can be skipped.

### Sequence and character blocks

`codonposset.nex` (25 lines) contains a DATA block and a CODONS block:

```text
#NEXUS
[MacClade 4.05 registered to Computational Biologist, University]


BEGIN DATA;
       DIMENSIONS  NTAX=2 NCHAR=22;
       FORMAT DATATYPE=DNA  MISSING=? GAP=- ;
MATRIX
[                           10        20 ]
[                           .         .  ]

Aegotheles         AAAAAGGCATTGTGGTGGGAAT   [22]
Aerodramus         ?????????TTGTGGTGGGAAT   [13]
;
END;
```

`NTAX=2 NCHAR=22` declares two taxa and 22 columns. `Aegotheles` has all 22
bases; `Aerodramus` has nine `?` characters followed by 13 bases. The
bracketed `[22]` and `[13]` after the rows are comments, not data: NEXUS
comments can appear anywhere whitespace can. The CODONS block assigns the
first ten columns to non-coding positions and the next twelve to codon
positions with the step syntax `\3`:

```text
BEGIN CODONS;
       CODONPOSSET * CodonPositions =
               N: 1-10,
               1: 11-22\3,
               2: 12-22\3,
               3: 13-22\3;
       CODESET  * UNTITLED = Universal: all ;
END;
```

The three codon-position sets are `11,14,17,20`, `12,15,18,21` and
`13,16,19,22`. `CODESET` names the genetic code, here `Universal`.

`vSysLab_Ganaspidium_multistate.nex` uses separate TAXA and CHARACTERS
blocks and a multistate `STANDARD` datatype:

```text
BEGIN CHARACTERS;
	DIMENSIONS NCHAR=14;
	FORMAT DATATYPE=STANDARD MISSING=? GAP=-
		SYMBOLS="012345"
	;
	CHARSET 'Head' = 1 2 3 4;
	CHARSET 'Mesosoma' = 5 6 7 8 9 10 11 12;
	CHARSET 'Forewing' = 13;
	CHARSET 'Metasoma' = 14;
```

The MATRIX rows each contain 14 character cells:

```text
		'Ganaspidium didionae' 1100242421(01)110
		'Ganaspidium eldiablo' 10000405210110
		'Ganaspidium flemingi' 10(02)(01)1411210110
		'Ganaspidium kolmaci' 010000(01)221(01)100
		'Ganaspidium konzaense' 12002424212100
		'Ganaspidium pusillae' 01(02)(01)141221(01)110
```

Parentheses group alternative states for one character, so `(01)` and `(02)`
are single cells, not two columns; that is why the rows have more visible
characters than `NCHAR=14`. The block's `CHARSTATELABELS` command names the
characters and their state labels, for example
`1 'Malar sulcus'/'simple' 'compound',` and longer descriptions for
characters 2 to 14.

### Sets, partitions and trees

`test_Nexus_input.nex` is the stress test: 122 lines, 9 taxa and 48
columns, with interleaved matrix rows, quoted names, nested comments,
charset and partition commands, an unknown block and a TREES block. Its
header and matrix start:

```text
begin data;
dimensions ntax=9 nchar=48;
format datatype=dna gap=- missing=? interleave=yes;
options gapmode=newstate;
taxlabels t1 
't2 the name' 
'isn''that [a] strange name?' 'one should be punished, for (that)!' 
t5 t6 t7 t8 t9;
```

and the matrix appears in two interleaved halves of 24 columns each. The
first half starts:

```text
matrix
t1                                      A-C-G-Tc-gtgtgtgctct-t-t
't2 the name'                           A-C-GcTc-gtg-----tct-t-t
```

The second half starts:

```text
t1                                      ------ac-gtgtgtgctct-t-t
t2_the_name                             ----acac-gtg-----tct-t-t
```

and its last row is `t9                                      cccccccc-cccccccccccNc-c`.
Each row in the second half repeats a taxon from the first half; concatenate
the halves per taxon to get 48 columns. `t2_the_name` in the second half is
the same taxon as `'t2 the name'` in the first, and the file's own comment
says so: `secont taxon name is spelled either with quotes or with
underscores`. Nucleotide letters appear in both cases, alongside `?`
missing, `-` gap and `N`.

The SETS block shows ranges, labels and the `\3` step operator:

```text
charset pos1=1-48\3;
charset pos2=b-final\3;
charset pos3=3-11\3 12-48\3;
charset mix=pos2 1; charset mux=mix 9 c3
;
taxset normal=1 3 4-6 8;
taxset tbyname1=3 t1-t6;
taxset tbyname2   =  't2 the_name' - t7;
```

`pos2=b-final\3` refers to character labels, including `b` and `final`,
which `charlabels` defined earlier. `taxset tbyname2` combines a quoted
taxon name containing an underscore with a range. `charpartition` and
`taxpartition` then group these named sets. The file also has a block the
reader should ignore:

```text
begin spam;
this is a unknown block;
and should be completely ignored;
end;
```

The TREES block uses a `translate` table so leaves in the tree strings are
numbers 1 to 9:

```text
begin trees;
translate

3 t1,                                   
4 't2 the name'                  
,1 'isn''that [a] strange name?',        
2 'one should be punished, for (that)!'
,
9 t5,                                
7 t6  ,
8 t7,                              
5
t8, 6 t9;

tree tree1 = [&R] [&W3.5] (1,(2,3),(4,(5,6,(7,(8,9)))));
tree tree1 = (1,(2,(4,(5,6,(7,(8,(9,3)))))));
tree tree1 = (1,(2:0.5,(4:0.3,(5:1.2,6:3.4,(7:1,(8:99.9,(9:99,3:0.98)12:13)33:0.44)1:2.0)3:4.0)0.3:0.4)10:100);
end;
```

The tree syntax inside the block is Newick (see `../newick/`). The third
tree adds branch lengths and internal node labels (`12`, `33`, `1`, `10`);
the first two are topologies without lengths. `[&R]` and `[&W3.5]` before
the first tree are bracket comments; programs that support command comments
can interpret them, while a generic NEXUS reader skips them.

### Things a reader must cope with

- **Quoting and underscores.** Single quotes protect names containing
  spaces, commas, parentheses or brackets. A literal apostrophe is written
  `''`, as in `'isn''that [a] strange name?'`. Quoted and unquoted names
  must be matched: `'t2 the name'` and `t2_the_name` are one taxon, and the
  file expects readers to treat an underscore as a blank for matching.
- **Comments everywhere.** Bracket comments occur between commands, inside
  the matrix, after sequence rows and even nested:
  `[ this is a [nested ] comment]`. Another comment contains `[&`:
  `[ a special commend was [& not cut out] here]`. A regex that stops at
  the first `]` breaks these; the parser must track bracket nesting.
- **Interleaved matrices.** With `interleave=yes`, each taxon appears once
  per block and only the concatenation of all its rows gives `NCHAR`
  columns. Comments can be interleaved between the rows.
- **Duplicate tree names.** The TREES block declares three trees all named
  `tree1`, with different contents. The last has branch lengths.
- **Translate tables and internal labels.** When a `translate` table is
  present, leaf labels in trees are numbers that map through it. The third
  tree also prints numbers after `)`, which are internal node labels, not
  taxa; the table only has entries 1 to 9.
- **Multistate cells.** In a `DATATYPE=STANDARD` matrix, `(01)` is one
  polymorphic character cell and `{01}` (not used here) is an uncertain
  cell. Do not count symbols inside parentheses as separate columns.
- **Case and whitespace.** Commands and keywords appear in upper and lower
  case (`BEGIN DATA;`, `begin data;`), and indentation uses spaces and
  tabs. Both must be accepted.

## Sources

- [Maddison, Swofford & Maddison (1997), NEXUS: an extensible file format for systematic information, Syst. Biol. 46:590-621](https://pubmed.ncbi.nlm.nih.gov/11975335/):
  the original format paper.
- [Nexus file, Wikipedia](https://en.wikipedia.org/wiki/Nexus_file):
  `#NEXUS` header, blocks, square-bracket comments, case-insensitivity and
  TAXA/CHARACTERS/TREES structure.
- [Biopython `Bio.Nexus` documentation](https://biopython.org/docs/latest/api/Bio.Nexus.html)
  and [source](https://github.com/biopython/biopython/blob/master/Bio/Nexus/Nexus.py):
  parsing of the sample files, including the interleaved matrix and the
  three `tree1` entries.
