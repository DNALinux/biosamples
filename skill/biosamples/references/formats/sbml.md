# SBML

SBML (Systems Biology Markup Language, 2003; Level 3 core + packages) is XML for
biochemical reaction network models — reactants, kinetic rate laws, events —
consumed by COPASI, libSBML, tellurium, BioModels.

**Files here (7):**

```text
README.md                                                         6.5 KB
algebraicrules.xml                                                4.7 KB
assignmentrules.xml                                               4.6 KB
enzymekinetics.xml                                                3.8 KB
events.xml                                                        4.5 KB
functiondef.xml                                                   3.1 KB
multicomp.xml                                                     5.8 KB
```

**Where they come from:** `algebraicrules.xml`, `assignmentrules.xml`, `enzyme*`, `events.xml`, `functiondef.xml`, `multicomp.xml` came from [libSBML sample-models/from-spec/level-3](https://github.com/sbmlteam/libsbml/tree/development/examples/sample-models/from-spec/level-3).

**Reference files:** Spec: [SBML L3](https://sbml.org/documents/specifications/) (SBML.org).

## The format, model and MathML

Every SBML file here is XML in the Level 3 Version 1 core namespace,
`http://www.sbml.org/sbml/level3/version1/core`, with `level="3" version="1"` on the
root. A model is a set of lists: compartments, species, parameters, reactions, rules,
events and function definitions. References inside the model are XML identifiers, not
offsets: a species names its compartment, a reaction names its reactants and products,
and MathML `<ci>` elements name species, parameters or compartments.

`algebraicrules.xml` shows the main building blocks:

```xml
<sbml xmlns="http://www.sbml.org/sbml/level3/version1/core" level="3" version="1">
    <model>
        <listOfCompartments>
            <compartment id="cell" size="1" spatialDimensions="3" constant="true"
                         units="litre"/>
        </listOfCompartments>
        <listOfSpecies>
            <species id="X0" compartment="cell" initialConcentration="1"
                     hasOnlySubstanceUnits="false" boundaryCondition="false"
                     constant="false" substanceUnits="mole"/>
            ...
        </listOfSpecies>
```

The model has five species (`X0`, `X1`, `T`, `S1`, `S2`), one parameter `Keq = 2.5`,
two reactions `in` and `out`, and two rules. The assignment rule sets `S2` from `S1`
using MathML:

```xml
<assignmentRule variable="S2">
    <math xmlns="http://www.w3.org/1998/Math/MathML">
        <apply>
            <times/>
            <ci> Keq </ci>
            <ci> S1 </ci>
        </apply>
    </math>
</assignmentRule>
```

The following `algebraicRule` expresses `S2 + S1 - T = 0` with nested
`<apply><minus/>` and `<apply><plus/>`. Reactions show the rest of the model structure:

```xml
<reaction id="in" reversible="false" fast="false">
    <listOfReactants>
        <speciesReference species="X0" stoichiometry="1" constant="true"/>
    </listOfReactants>
    <listOfProducts>
        <speciesReference species="T" stoichiometry="1" constant="true"/>
    </listOfProducts>
    <kineticLaw>
        <math xmlns="http://www.w3.org/1998/Math/MathML">
            <apply>
                <times/>
                <ci> k1 </ci>
                <ci> X0 </ci>
                <ci> cell </ci>
            </apply>
        </math>
        <listOfLocalParameters>
            <localParameter id="k1" value="0.1" units="per_second"/>
        </listOfLocalParameters>
    </kineticLaw>
</reaction>
```

`assignmentrules.xml` has two assignment rules for `S1` and `S2`; `enzymekinetics.xml`
has an enzyme mechanism with species `E`, `S`, `P`, `ES`, one reversible reaction
`veq` and one irreversible `vcat` in a compartment of `1e-14` litre; `events.xml` has
two rate rules and two events whose triggers compare `P1` with `tau = 0.25`;
`functiondef.xml` defines `f` as a lambda of `x` computing `x * 2` and calls it in
`reaction_1`; `multicomp.xml` has compartments `cytoplasm` (size 5) and `nucleus`
(size 1), four species and four reactions (`production`, `transport`, `transformation`,
`degradation`).

### Things a reader must cope with

- **Namespaces vary in prefix.** Most files put SBML in the default namespace and
  MathML in a default namespace on `<math>`. `events.xml` uses `math:` on every MathML
  element and `sbml:units` on numbers; `functiondef.xml` uses a nested default MathML
  namespace and `sbml:units`. Match by namespace URI, not prefix.
- **`listOf` wrappers and order.** A list is optional and appears only if nonempty. Do
  not require a fixed sequence of lists inside `<model>`; look for the list you need.
- **MathML is a tree, not a string.** Operators such as `<times/>` and `<minus/>`
  precede their operands inside `<apply>`, and identifiers appear in `<ci>` elements
  with whitespace inside the tags (`<ci> Keq </ci>`). A reader must parse the tree and
  resolve `<ci>` names against species, parameters and compartments.
- **Rules versus reactions versus events.** Assignment and rate rules constrain
  species values over time, algebraic rules add an equation, and events change values
  when a trigger turns true. All four can appear in one model; this folder separates
  them into separate files for testing.
- **Local and global parameters.** In `algebraicrules.xml`, `k1` and `k2` are local
  parameters inside each kinetic law, while `Keq` is a global model parameter; they use
  the same `<ci>` syntax.
- **Units are separate declarations.** The files define unit definitions such as
  `per_second` and `litre_per_mole_second`, and attach `units` attributes to
  compartments, species or parameters. `multicomp.xml` leaves compartment units unset
  and mixes `initialAmount` (multicomp) with `initialConcentration` (events), which
  changes how amounts are computed.
- **XML details.** Values can have spaces around `=` (`value = "1"` in
  `functiondef.xml`), and one model name is spelled `LotkaVolterra_tranport`; validate
  identifiers exactly as written.

## Sources

- [SBML specifications](https://sbml.org/documents/specifications/): Level 3 Version 1
  core specification and package documents.
- [SBML Level 3 Version 1 core specification](https://sbml.org/specifications/sbml-level-3/version-1/core/):
  normative model elements, MathML and units.
- [MathML Version 3](https://www.w3.org/TR/MathML3/): the embedded MathML syntax and
  elements.
- [libSBML sample models from the specifications](https://github.com/sbmlteam/libsbml/tree/development/examples/sample-models/from-spec/level-3):
  origin of the six XML files.
