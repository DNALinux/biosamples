# SMILES

SMILES (Simplified Molecular Input Line Entry System, Weininger 1988; Daylight) encodes molecules as plain
strings — the most compact chemical identifier text format in use; canonical variants and
InChI interoperate through Open Babel and RDKit.

**Files here (3):**

```text
FormulaTest.smi                                                   2.1 KB
README.md                                                         5.0 KB
aromatics.smi                                                     1.4 KB
```

**Where they come from:** `FormulaTest.smi`, `aromatics.smi` from [openbabel test data](https://github.com/openbabel/openbabel/tree/master/test).

**Reference files:** Spec: the [Daylight SMILES](https://www.daylight.com/dayhtml/doc/theory/theory.smiles.html) theory page; [OpenSMILES](http://opensmiles.org/opensmiles/spec-3.0.html) is the open standard.

## The format, one molecule per line

A `.smi` file is plain text with one molecule per line: a SMILES string, then
whitespace, then an optional name. The name can contain spaces, so split only
at the first whitespace. `aromatics.smi` has 50 such lines, each an aromatic
ring or ring system and its name:

```text
c1ccco1 furan
c1cccs1 thiophene
c1ccc[se]1 selenophene
c1ccccc1 benzene
c12ccccc1cccc2 naphthalene
c1cc(c2ccccc2)n(c2ccccc2)c1 1,2-diphenyl-pyrrole
[nH]1nncc1 1H-1,2,3-triazole
C1=[C+]N=CN1 PubChem CID59426909
```

The SMILES string shows the atoms and their connections: `c`, `n`, `o` and `s`
in lowercase are aromatic atoms; `[se]` and `[nH]` are bracketed atoms
(aromatic selenium, aromatic nitrogen with a hydrogen); ring closures use the
digits following `c1`, `c2` and their repeats (`c1ccco1`, `c12ccccc1cccc2`);
branches are in parentheses; bonds are implicit single bonds unless marked with
`=` or `#` (`C1=[C+]N=CN1`, `C[N+]#[C-]`); a dot separates disconnected
fragments (`[Na+].[Br-]`). Charges and isotopes appear in square brackets:
`[C+]`, `[NH+]`, `[O-]`, `[Na+]`, `[2H]`, `[1H]`, `[CH0]`.

`FormulaTest.smi` tests formulas and contains 69 lines. It mixes tab-separated
and space-separated records and also includes prose lines. Some examples:

```text
C		CH4
[2H][H]		HD
[Na+].[Br-]               NaBr
C[N+]#[C-]  CH3NC
Cc                          ethyl radical  C2H5
```

Several lines give different SMILES for the same formula, for example
`[N][O]` and `[N]=O` for NO, and `ON(=O)=O` and `O[N+]([O-])=O` for HNO3.
The last block is introduced by the sentence "The following lines test an
extension to SMILES" and contains strings such as `Cc`, `c1ccccc1c`, `Oo`, `o`,
`n=O` and `cccc`.

### Things a reader must cope with

- **Prose lines are not marked as comments.** `FormulaTest.smi` contains lines
  such as `Using the --append formula option` and a following sentence about
  comparing the expected formula with the one calculated by OpenBabel, in the
  same file as SMILES records. No line in either file starts with `#`. The
  file itself says that Open Babel's `-e` option ("Continue with next option
  after error, if possible") is needed to input these lines, otherwise "these
  comments are seen as invalid SMILES and the conversion stops". A strict
  parser will report them as errors unless it skips prose or is told to
  continue after errors.
- **Split only once.** `PubChem CID59426909` in `aromatics.smi` and
  `guanidine hydrochloride CN3H6Cl` in `FormulaTest.smi` are names, not
  additional columns. Splitting on every whitespace character and expecting
  two tokens per line will lose or truncate names. Some lines also have
  trailing spaces.
- **Case matters.** `c1ccccc1` is aromatic benzene while `C` is an aliphatic
  carbon; `Oo` and `o` are not the same as `O`; `[se]` is a bracketed atom.
  A reader that lowercases or uppercases the string changes the molecule.
- **Open Babel extensions are mixed in.** The block introduced by "The
  following lines test an extension to SMILES" includes `Cc`, `Oo`, `o`,
  `n=O`, `cccc` and `Os(=O)=O`. These are not the ordinary Daylight/OpenSMILES
  subset; a standard parser may reject them.
- **No header or counts.** Neither file has a header line, a count of records
  or a version marker. The first non-prose line is data, and record boundaries
  are the line breaks.

## Sources

- [Daylight Theory: SMILES](https://www.daylight.com/dayhtml/doc/theory/theory.smiles.html):
  the Daylight description of SMILES syntax, aromatic atoms, ring closures,
  branches, charges and disconnected structures.
- [OpenSMILES specification](http://opensmiles.org/opensmiles.html): the open
  standard and grammar for SMILES.
- [Open Babel, SMILES format](https://openbabel.org/docs/FileFormats/SMILES_format.html):
  the Open Babel reader and writer options, including how it relates to the
  OpenSMILES specification.
- [Open Babel, Radicals and SMILES extensions](https://openbabel.org/docs/Features/Radicals.html):
  Open Babel's documentation of its radical and SMILES extensions.
- [Open Babel test data](https://github.com/openbabel/openbabel/tree/master/test):
  the source of `FormulaTest.smi` and `aromatics.smi`.
