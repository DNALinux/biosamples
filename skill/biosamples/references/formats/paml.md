# PAML control files

.ctl files configure PAML (Yang, 1997, 2007) codon and nucleotide model analyses
(codeml, baseml): sequence file, tree file, model, omega settings. They are the only
'interface' PAML exposes from the command line.

**Files here (3):**

```text
NSsite3.ctl                                                       0.4 KB
README.md                                                         6.2 KB
baseml.ctl                                                        1.7 KB
```

**Where they come from:** `baseml.ctl` and `NSsite3.ctl` from [Biopython Tests/PAML](https://github.com/biopython/biopython/tree/master/Tests/PAML).

**Reference files:** Format reference: the [PAML manual](http://abacus.gene.ucl.ac.uk/software/paml.html).

## The format, option by option

A PAML control file is a plain-text list of `key = value` lines. Blank
lines and text after `*` are comments; PAML's source also treats `#` as a
comment character, though these files use only `*`. Spaces are required on
both sides of the equals sign, and the order of options does not matter.
The keys name three files (`seqfile`, `treefile`, `outfile`) and set model
and analysis options.

`baseml.ctl` is 36 lines with CRLF line endings:

```text
      seqfile = PAML/alignment.phylip
     treefile = PAML/species.tree

      outfile = temp.out       * main result file
        noisy = 0   * 0,1,2,3: how much rubbish on the screen
      verbose = 0   * 1: detailed output, 0: concise output
      runmode = 0   * 0: user tree;  1: semi-automatic;  2: automatic
                    * 3: StepwiseAddition; (4,5):PerturbationNNI

        model = 6   * 0:JC69, 1:K80, 2:F81, 3:F84, 4:HKY85
                    * 5:T92, 6:TN93, 7:REV, 8:UNREST, 9:REVu; 10:UNRESTu
```

Here `model = 6` selects TN93, `Mgene = 1` requests separate parameters per
gene, `clock = 0` disables the molecular clock, `fix_kappa = 0` estimates
kappa from an initial value of 5, `alpha = 0.5`, `ncatG = 5`, and
`cleandata = 1` removes sites with ambiguity data. `Small_Diff = 7e-6` uses
scientific notation. The indented lines beginning with `*` after `runmode`
and `model` are continuation comments listing the allowed values of the
option above them, not options themselves. Three options are commented out
in this file:

```text
*        ndata = 100
*        icode = 0  * (with RateAncestor=1. try "GC" in data,model=4,Mgene=4)
*  fix_blength = -1  * 0: ignore, -1: random, 1: initial, 2: fixed
```

The `nparK` line is indented with a tab rather than spaces, and
`fix_rho = 1`, `rho = 0` and `method = 0` follow later in the file.

`NSsite3.ctl` is the codeml counterpart: 25 lines, LF line endings, no
comments, and a different set of keys:

```text
seqfile = ../../Alignments/alignment.phylip
outfile = NSsite3.out
treefile = ../../Trees/species.tree
verbose = 0
CodonFreq = 2
cleandata = 1
fix_blength = 1
NSsites = 3
fix_omega = 0
clock = 0
runmode = 0
```

The remaining keys are `fix_kappa = 0`, `fix_alpha = 1`, `alpha = 0`,
`method = 0`, `Malpha = 0`, `RateAncestor = 0`, `icode = 0`, `seqtype = 1`,
`omega = 1`, `getSE = 0`, `noisy = 0`, `Mgene = 0`, `kappa = 4.54006` and
`model = 0`. In codeml, `seqtype = 1` selects codon data, `CodonFreq = 2`
is the F3x4 codon-frequency model, `NSsites = 3` is the M3 discrete site
model, `fix_omega = 0` estimates omega from the starting value `omega = 1`,
and `fix_kappa = 0` estimates kappa from `kappa = 4.54006`. `fix_alpha = 1`
with `alpha = 0` fixes a constant rate across sites. `fix_blength = 1`
uses initial branch lengths.

Neither control file can run in this folder as it stands: `baseml.ctl`
names `PAML/alignment.phylip` and `PAML/species.tree`, while `NSsite3.ctl`
names `../../Alignments/alignment.phylip` and `../../Trees/species.tree`.
The output files `temp.out` and `NSsite3.out` are also not here. This
folder holds only the control files.

### Things a reader must cope with

- **Spaces around `=`.** PAML's control-file rules require a space on each
  side of the equals sign. Both files follow this, with leading
  indentation before the key and trailing comments after many values.
- **Comments and commented-out options.** Text after `*` is a comment, and
  a line beginning with `*` is ignored entirely. `baseml.ctl` has
  commented-out `ndata`, `icode` and `fix_blength` lines; they are not
  active settings.
- **Continuation comments.** Lines such as
  `* 5:T92, 6:TN93, 7:REV, ...` belong to the option list above and start
  with `*` in column 1. Do not read them as option keys.
- **Mixed case keys.** Keys include `RateAncestor`, `CodonFreq`, `NSsites`,
  `Mgene`, `Small_Diff`, `Malpha` and `fix_kappa`. Copy the
  spelling from the manual rather than lowercasing.
- **Line endings and tabs.** `baseml.ctl` uses CRLF; `NSsite3.ctl` uses LF.
  `baseml.ctl` also has a tab indentation on one line. Strip `\r` and treat
  tabs as whitespace.
- **Program-specific keys.** `baseml.ctl` contains nucleotide-model keys
  such as `nhomo`, `fix_rho`, `rho` and `nparK`; `NSsite3.ctl` contains
  codon-model keys such as `CodonFreq`, `NSsites`, `omega`, `fix_omega`
  and `seqtype`. Not every key applies to every PAML program.
- **Special numeric values.** In `baseml.ctl`, `alpha = 0` is documented
  in its trailing comment as infinity, meaning a constant rate, not a
  gamma shape of zero.

## Sources

- [PAML repository and documentation](https://github.com/abacus-gene/paml)
  and the [PAML manual PDF](https://github.com/abacus-gene/paml/blob/master/doc/pamlDOC.pdf):
  program options and control-file reference.
- [PAML wiki: Control file](https://github.com/abacus-gene/paml/wiki/Control-file),
  [BASEML](https://github.com/abacus-gene/paml/wiki/BASEML) and
  [CODEML](https://github.com/abacus-gene/paml/wiki/CODEML): spaces on both
  sides of `=`, blank lines and `*` lines as comments, option order, and
  option descriptions.
- [Yang (1997), PAML: a program package for phylogenetic analysis by
  maximum likelihood, Comput. Appl. Biosci. 13:555-556](https://pubmed.ncbi.nlm.nih.gov/9367129/)
  and [Yang (2007), PAML 4, Mol. Biol. Evol. 24:1586-1591](https://pubmed.ncbi.nlm.nih.gov/17483113/):
  the PAML citations.
- [PAML `codeml.c` source](https://github.com/abacus-gene/paml/blob/master/src/codeml.c):
  `CodonFreq` values (0 equal, 1 F1x4, 2 F3x4, 3 Fcodon) and the
  `NSsites = 3` M3 code path; the comment characters `*#`.
