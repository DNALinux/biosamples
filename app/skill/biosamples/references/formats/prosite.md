# PROSITE

PROSITE (Bairoch, 1991) records protein domains, families and functional sites as
regular-expression signature patterns (`ps00107.txt` style) with per-entry documentation
files (`pdoc00100.txt`). Consumed by ScanProsite, PRATT and Biopython's Bio.Prosite.

**Files here (5):**

```text
README.md                                                         6.9 KB
pdoc00100.txt                                                     6.0 KB
pdoc00144.txt                                                     2.6 KB
ps00107.txt                                                      55.9 KB
ps00159.txt                                                       0.8 KB
```

**Where they come from:** Pattern + documentation files from [Biopython Tests/Prosite](https://github.com/biopython/biopython/tree/master/Tests/Prosite).

**Reference files:** No reference/index file; the PROSITE manual documents both record kinds.

## The format, entry records and documentation records

Two kinds of file are here: `psNNNNN.txt` signature entries, which hold a
pattern and its database statistics, and `pdocNNNNN.txt` documentation entries,
which hold prose about a protein family or domain. Entry files are made of
two-letter tags at the start of each line and end with `//`. `ps00159.txt` is
small enough to show in full:

```text
ID   ALDOLASE_KDPG_KHG_1; PATTERN.
AC   PS00159;
DT   APR-1990 (CREATED); NOV-1995 (DATA UPDATE); JUL-2005 (INFO UPDATE).
DE   KDPG and KHG aldolases active site.
PA   G-[LIVM]-x(3)-E-[LIV]-T-[LF]-R.
NR   /RELEASE=49.3,212425;
NR   /TOTAL=12(12); /POSITIVE=9(9); /UNKNOWN=0(0); /FALSE_POS=3(3);
NR   /FALSE_NEG=1; /PARTIAL=0;
CC   /TAXO-RANGE=???P?; /MAX-REPEAT=1;
CC   /SITE=8,active_site;
CC   /VERSION=1;
DR   P00885, ALKD_PSEPU , T; P0A957, ALKH_ECO57 , T; P0A956, ALKH_ECOL6 , T;
DR   P0A955, ALKH_ECOLI , T; P38448, ALKH_ERWCH , T; P44480, ALKH_HAEIN , T;
DR   P0A958, ALKH_SHIFL , T; O83578, ALKH_TREPA , T; Q00384, ALKH_ZYMMO , T;
DR   P50846, ALKH_BACSU , N;
DR   Q9WV82, TLR4_CRIGR , F; Q9QUK6, TLR4_MOUSE , F; Q9QX05, TLR4_RAT   , F;
3D   1EUA; 1EUN; 1FQ0; 1FWR; 1MXS; 1VHC;
DO   PDOC00144;
//
```

The tags in an entry file are:

| Tag | Contents in `ps00159.txt` |
|---|---|
| `ID` | entry name and type, `ALDOLASE_KDPG_KHG_1; PATTERN.` |
| `AC` | accession, `PS00159;` |
| `DT` | creation and update dates |
| `DE` | short description |
| `PA` | the signature pattern |
| `NR` | database release and hit statistics |
| `CC` | taxonomy range, repeat limit, site and version annotations |
| `DR` | database entries with status codes |
| `3D` | PDB identifiers (`1EUA; 1EUN; ...`) |
| `DO` | documentation entry (`PDOC00144`) |
| `//` | end of the entry |

The `NR` statistics in `ps00159.txt` are `/POSITIVE=9(9)`, `/FALSE_POS=3(3)`
and `/FALSE_NEG=1`, and the `DR` lines hold 13 entries with status codes: 9
`T`, 3 `F` and 1 `N`. The `PA` line shows the pattern syntax:

- `-` separates the elements of the pattern.
- `[LIVM]` accepts one of L, I, V or M; `[LIV]` accepts one of L, I or V.
- `x` accepts any amino acid; `x(3)` repeats it three times.
- `.` at the end closes the pattern.

The larger `ps00107.txt` shows a pattern continued over two `PA` lines and the
`{...}` exclusion syntax:

```text
PA   [LIV]-G-{P}-G-{P}-[FYWMGSTNH]-[SGA]-{PW}-[LIVCAT]-{PD}-x-[GSTACLIVMFY]-
PA   x(5,18)-[LIVMFYWCSTAR]-[AIVP]-[LIVMFAGCKR]-K.
```

Here `{P}` excludes P, `{PW}` excludes P and W, and `x(5,18)` accepts any run
of 5 to 18 residues. The first `PA` line ends with `-`, so the two lines join
directly into one pattern. `ps00107.txt` has 750 lines and 2126 `DR` entries,
with statuses 1689 `T`, 324 `N`, 83 `F` and 30 `P`; those counts match the
`NR` numbers `/POSITIVE=1706(1689)`, `/FALSE_NEG=324`, `/FALSE_POS=83(83)` and
`/PARTIAL=30`.

Documentation entries use brace markers rather than the two-letter tags. The
start and end of `pdoc00144.txt`:

```text
{PDOC00144}
{PS00159; ALDOLASE_KDPG_KHG_1}
{PS00160; ALDOLASE_KDPG_KHG_2}
{BEGIN}
*************************************************
* KDPG and KHG aldolases active site signatures *
*************************************************
```

The prose, consensus patterns and references follow, and the file ends with
`{END}`. `pdoc00100.txt` starts with `{PDOC00100}` and lists four signatures:
`{PS00107; PROTEIN_KINASE_ATP}`, `{PS00108; PROTEIN_KINASE_ST}`,
`{PS00109; PROTEIN_KINASE_TYR}` and `{PS50011; PROTEIN_KINASE_DOM}`.

### Things a reader must cope with

- **Patterns continue across `PA` lines.** In `ps00107.txt`, the first `PA`
  line ends with `-` and the second starts with `x(5,18)`. Concatenate the
  `PA` values (after stripping the `PA` tag) rather than reading only the first
  line; the final `.` marks the end of the assembled pattern.
- **`PA` lines and prose patterns are not the same text.** `pdoc00144.txt`
  prints consensus patterns in wrapped prose with indentation, while the
  `ps00159.txt` entry has a single `PA` line. Parse the `PA` lines of the
  `ps` file for the machine-readable pattern.
- **Documentation entries cover several signatures.** `pdoc00144.txt` refers
  to both PS00159 and PS00160, but only `ps00159.txt` is present in this
  folder. `pdoc00100.txt` refers to PS00107, PS00108, PS00109 and PS50011,
  while only `ps00107.txt` is present. A `DO` link can therefore point to a
  documentation entry that describes more signatures than the folder holds.
- **`DR` status codes need the statistics.** In `ps00159.txt` the 9 `T`,
  3 `F` and 1 `N` codes line up with `/POSITIVE`, `/FALSE_POS` and
  `/FALSE_NEG`; in `ps00107.txt` the 1689 `T`, 324 `N`, 83 `F` and 30 `P`
  entries line up with the counts in the `NR` lines. The `DR` lines are long
  and wrap across many lines, and one line can hold several
  `accession, name, status` entries separated by semicolons.
- **Not a fixed-column format for the prose.** The `pdoc` files are a prose
  format enclosed by `{...}` markers and `{BEGIN}`/`{END}` lines. They contain
  references, contact addresses and a licence block, and should not be parsed
  as `ID`/`AC` records.
- **Large trailing lists.** In `ps00107.txt`, most of the 750 lines are `DR`
  and `3D` lists; the pattern is only the two `PA` lines near the top. A
  reader that stops after the pattern still needs to scan to `//` to know the
  record ended.

## Sources

- [PROSITE](https://prosite.expasy.org/): the database home page.
- [PROSITE user manual](https://prosite.expasy.org/prosuser.html): the manual
  for the database and its entry and documentation records.
- [ScanProsite user manual](https://prosite.expasy.org/scanprosite/scanprosite_doc.html):
  the pattern syntax: `x` for any residue, `[ ]` for accepted residues, `{ }`
  for excluded residues, `-` separators, repetitions such as `x(3)` and
  `x(2,4)`, and `.` to close a pattern.
- [PROSITE entry PS00159](https://prosite.expasy.org/PS00159) and
  [documentation PDOC00144](https://prosite.expasy.org/PDOC00144): the online
  versions of two files in this folder.
- [Biopython Tests/Prosite](https://github.com/biopython/biopython/tree/master/Tests/Prosite):
  the source of the files here.
