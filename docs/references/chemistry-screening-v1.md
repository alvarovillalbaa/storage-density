# Reaction screening v1

Added 2026-11-16. This additive module is `chemistry-screening/1.0.0` and is
separate from the frozen EN-02 v0.1.0 simulator, parameters, protocols and first
outcomes. It answers a preliminary chemistry question: **how much charge can
the declared balanced reaction transfer per complete reactant mass?** Its
voltage range is an input assumption. It does not infer a material voltage,
thermodynamic feasibility, reversible storage, kinetics, cycle life or a pack.

```sh
PYTHONPATH=src:successors/chemistry-screening-v1/src python3.12 - <<'PY'
import json
from pathlib import Path
from storage_chemistry_v1 import screen_reaction

screen = json.loads(Path("successors/chemistry-screening-v1/examples/chemistry-screening-v1.json").read_text())
print(json.dumps(screen_reaction(screen), indent=2))
PY
PYTHONPATH=src:successors/chemistry-screening-v1/src python3.12 -m unittest discover -s successors/chemistry-screening-v1/tests
```

The JSON example is a **formal water-formation bookkeeping fixture**, using
rounded illustrative H/O molar masses and an arbitrary 1–2 V sensitivity. It is
not a battery proposal, fuel-cell performance prediction or a comparison of
chemistries. No material ranking or empirical dataset is bundled.

## Equations and provenance

The [BIPM SI definition](https://www.bipm.org/en/measurement-units/) fixes
`e = 1.602176634 × 10^-19 C` and `N_A = 6.02214076 × 10^23 mol^-1` exactly.
Thus `F = N_A e = 96485.3321233100184 C/mol`, consistent with the
[NIST CODATA table](https://physics.nist.gov/cuu/pdf/wall_2022.pdf).
These primary sources were inspected on 2026-11-16. The exact decimal constant
is retained in the result; JSON numerical outputs use floating-point rounding.
Constant construction and calculations use a private 50-digit decimal context,
independent of the caller's global precision.

For `n` moles of transferred electrons per complete reaction basis:

- `Q_Ah = n F / 3600`.
- `M_kg = sum(consumed_species_moles × molar_mass_g_mol) / 1000`.
- Theoretical specific capacity is `Q_Ah / M_kg` in Ah/kg (numerically mAh/g).
- Conditional specific energy is `Q_Ah × assumed_mean_V / M_kg` in Wh/kg.
- A dilution sensitivity is `Q_Ah × assumed_mean_V × utilization /
  (M_kg + inactive_mass_kg_per_reaction)`.

The voltage must be a mean over the transferred charge, not an isolated peak
voltage. A supplied range is a deterministic sensitivity, not a confidence
interval or an independently established thermodynamic upper bound. Balanced
atoms and charge alone cannot prove the proposed chemistry occurs. Species
phase, voltage conditions, atomic-mass source, reaction source, mass boundary,
rights and evidence class are explicit provenance fields. Atomic masses are
caller inputs, bounded to 0.001–10000 g/mol for numerical support; they are not
looked up or validated against isotope distributions. Molecular mass sums
atomic bookkeeping; electron and chemical binding-energy mass changes are
neglected at this chemical screening precision.

Two half-reactions use signed integer coefficients, negative for consumed
species and positive for products. Electrons use the same convention.
Each half must conserve every declared element and electric charge including
electrons. One half produces electrons and the other consumes them. The API
scales both by their electron-count least common multiple and cancels shared
species. Every remaining reactant must be declared `carried` or `external`.
The entire consumed counterreactant mass is **always** in the specific-energy
denominator. External oxygen, water or another reactant cannot disappear from
the chemistry comparison. Its mass remains separately visible in the ledger.
Catalysts, electrolyte inventory and other net-unchanged material do not appear
in net reaction mass; their required inventory belongs in the inactive mass.

The example yields `2 H2 + O2 -> 2 H2O`, four electron moles, 36 g complete
reactants and about 107.206 Ah per reaction basis. With the declared 18 g
inactive mass and 50% utilization, the diluted specific energy is exactly one
third of the active-reactant sensitivity. Marking O2 external changes the supply
ledger but does not inflate the specific energy by excluding its 32 g.

## Connection to pack research

The existing [pack model](model.md) sums cells, enclosure, busbars, protection,
controls and thermal hardware, then checks duty-cycle delivery, current,
voltage, temperature and retained capacity. This screen is an earlier stage:
`active-reaction energy × utilization × active_mass / installed_mass` shows
mass dilution only. It cannot supply those dynamic constraints or establish
gravimetric/volumetric pack feasibility. All-reactant plus inactive mass is a
comparison denominator, not a mission-varying carried mass model for an open
system. No volumetric density is inferred without a supported volume model.

Advancing a candidate into the pack SDK still requires evidence for cell
voltage curves, usable stoichiometric window, resistance, rate/temperature
behavior, component mass, thermal properties and degradation, together with
specimen/lot holdouts. Full mass accounting can reject an exaggerated claim;
it cannot establish measured chemistry superiority. The current pack simulator
continues to accept only explicitly hypothetical inputs.

## Verification boundary

The new numerical tests independently compute charge from the exact SI
integer mantissas; audit atom/charge/electron cancellation, complete reactant
mass, dilution and stoichiometric scaling; and reject missing mass boundaries,
nonfinite values and malformed reactions. They establish implementation
behavior on authored analytic fixtures. They add zero independent measured
specimens and do not extend the old study's claims. No old frozen source file
or outcome is changed by this extension.
Code and tests live under `successors/chemistry-screening-v1/`, outside the
original study's source/test discovery globs, so `check_freeze()` retains the
exact preregistered input set. The original pack API is unchanged.

The [retained example output](../../successors/chemistry-screening-v1/results/example-result.json)
and [verification receipt](../results/2026/11-16/chemistry-screening-v1-verification.json)
record the new analytic checks and preserved pack replay boundary.
