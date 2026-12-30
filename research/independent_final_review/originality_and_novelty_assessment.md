# Originality and novelty assessment

Skeptical assessment of what is genuinely original versus standard. Audit only.

## Framework

- **Established neuroscience**: not original to this project.
- **Established modeling technique**: not original.
- **Existing finding reproduced**: not original.
- **New combination/implementation here**: a modest, defensible contribution if correctly scoped.
- **Mathematical behavior observed in this model**: a result about this model, not about biology.
- **Needs further validation**: label honestly.

Important caveat applied throughout: I did **not** do a priority/literature search, so I cannot establish that any element is novel *in the field*. Claims below are scoped to "defensible as a project contribution", not "first in the literature". The documents should say the same.

## The five proposed contributions

1. **Combining neuron, astrocyte, and microglia mechanisms in a reward circuit.**
   - Status: a **new combination/implementation** at the project level, but neuron-glia and tripartite-synapse models exist in the literature (e.g. astrocyte-glutamate and neuroinflammation ODE models were found in prior stages). Defensible as "we built an integrated neuron-astrocyte-microglia reward-circuit model", **not** as "the first" such model. Priority would require a dedicated literature search that was not done.

2. **Comparing five independently saved experimental conditions.**
   - Status: standard software/experiment-management functionality, well implemented. A legitimate engineering contribution (reproducible, immutable, hash-verified storage), **not** a scientific novelty. Should be presented as solid methodology, not a discovery.

3. **Demonstrating recovery and persistent mathematical states (bistability).**
   - Status: a **verified mathematical property of this model** (two no-input equilibria; confirmed in `reference_bistability_diagnostic.md`). Bistability/multistability in ODE models is a well-known phenomenon, so the behavior type is not novel; that *this* model exhibits it, and where its boundary lies, is a genuine result about this model. Must be framed as "model behavior", which the docs do.

4. **Parameter sensitivity and identifiability analysis.**
   - Status: standard applied-math technique, carefully executed. The specific findings (V_G/K_G joint identifiability and boundary, V_G*U confound, eta2*lambda2 structural degeneracy, r7/k_X7 near-degeneracy) are **real results about this model** and are the strongest technical work in the project. Defensible and well-documented; the methods are established, the application to this model is the contribution.

5. **Documenting why current evidence does not justify disorder-specific values.**
   - Status: this is the project's **most distinctive and defensible contribution** - a structured, reproducible, negative result (0 of 68 disorder-parameter cells defensible) that is honest rather than impressive. Negative/identifiability results of this kind are underreported, so the *rigor and transparency* are a real strength, even though "we found we cannot calibrate" is not a positive discovery.

## Strongest defensible contributions (ranked)

1. The disciplined evidence-and-identifiability method that concluded "no defensible disorder values yet" and refused to fabricate differences (contributions 5 + 4 together). This is the honest, teachable core.
2. The integrated neuron-astrocyte-microglia reward-circuit implementation (contribution 1), scoped as an implementation, not a first.
3. The reproducible five-experiment workflow and storage (contribution 2) as sound methodology.

## What the documents should avoid claiming

- Do not call the model or any mechanism "novel" or "first" without a priority search. The current docs are mostly careful (they say "originality" in `final_project_readiness_report.md` section 5 and list the three items above), but the word "originality" there should be read as "distinctive project features", and the bistability and integration items should keep their "model behavior" / "implementation" scoping. No correction is mandatory, but see `required_documentation_corrections.md` item O1 for an optional one-line caveat.

## Verdict

The originality claims in the prep documents are modest and mostly correctly scoped. The honesty method is the real contribution. No originality claim is overstated to the point of being misleading, provided "originality" is understood as project-level distinctiveness and not field-level priority.
