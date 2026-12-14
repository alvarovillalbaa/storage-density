# Standard-state reaction thermodynamics

Added 2026-11-16, version `en02/standard-thermodynamics/1.0.0`. This additive
producer derives chemical reference work and heat from sourced enthalpy and
entropy, rather than the older chemistry screen's assumed voltage. It preserves
the original pack study, chemistry screen and measured-intake evidence.

The supported reaction basis is exactly one mole of water:
`H2(g) + 0.5 O2(g) → H2O(liquid or ideal-gas reference)`, transferring two moles
of electrons. Temperature is 298.15 K, standard pressure is 100000 Pa and all
activities are unity. The gas-water result is a hypothetical ideal-gas standard
state, not stable 1 bar steam operation at 298.15 K. There is no off-standard
pressure/activity correction or temperature extrapolation.

The coherent thermochemical dataset is the 298.15 K row of NIST-JANAF's
[hydrogen reference](https://janaf.nist.gov/tables/H-050.html),
[oxygen reference](https://janaf.nist.gov/tables/O-029.html),
[liquid water](https://janaf.nist.gov/tables/H-063.html) and
[gas water](https://janaf.nist.gov/tables/H-064.html) tables. All were inspected
on 2026-11-16. The selected central Hf/S values are transcribed in the immutable
[source card](../../successors/standard-thermodynamics-v1/reference.json).
NIST WebBook's CODATA-review values differ slightly for oxygen and gas-water
entropy; they are not silently mixed into this JANAF calculation. No Shomate
polynomial is evaluated; the gas-water fit shown in WebBook starts at 500 K.

Mass bookkeeping uses the NIST WebBook identity-header molecular weights for
[H2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Mask=1) and
[O2](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=1), 2.01588 and
31.99880 g/mol. Water mass is derived by exact stoichiometric closure as
18.01528 g/mol. This is a separate declared mass convention, not an assertion
of isotopic composition or metrological precision. The independently rounded
WebBook water mass, 18.0153, is not used. JANAF PDF mass-header screenshots were
unviewable; those headers were not verified or relied on. A 7.8 MB PDF download
was avoided. Only selected factual transcriptions and citations are retained;
no bulk database/table copy or blanket open-license claim is made.

For signed stoichiometric coefficients, products positive:

- `ΔH° = Σν Hf°`, `ΔS° = Σν S°`, `ΔG° = ΔH° − T ΔS°`.
- Reversible electrical work is `−ΔG°`, the maximum non-expansion work under
  the declared ideal electrochemical conversion and standard conditions.
- Enthalpy release is `−ΔH°`; reversible heat rejection is
  `−T ΔS° = (−ΔH°) − (−ΔG°)`.
- Reversible voltage is `−ΔG°/(2F)`; thermoneutral voltage is `−ΔH°/(2F)`.

`F = 96485.3321233100184 C/mol` follows exactly from the SI definitions of the
elementary charge and Avogadro constant, documented in the preserved
[chemistry screen](chemistry-screening-v1.md). Decimal calculations use a fresh
fully specified 50-digit context, including rounding, exponent limits and traps.
Caller context changes cannot relabel the calculation. The implementation hash
is cached at import; later file drift refuses a calculation rather than labeling
old loaded functions with a new file's hash. Source-card drift also refuses.
Long decimal output is arithmetic precision, not physical uncertainty. Only
central tabulated values are used; no uncertainty model is provided.

| Product reference | ΔH° (J/mol water) | ΔG° (J/mol water) | Reversible V | Thermoneutral V | Reversible heat rejected (J/mol water) |
|---|---:|---:|---:|---:|---:|
| Liquid water | −285830 | −237141.061475 | 1.228897 | 1.481210 | 48688.938525 |
| Ideal-gas water | −241826 | −228582.326075 | 1.184544 | 1.253175 | 13243.673925 |

The liquid/gas enthalpy difference is 44004 J/mol; their entropy difference is
118.884 J/(mol K). These are phase-reference differences, not competing material
performance rankings. JANAF's independently displayed formation-Gibbs values
agree within 0.061475 and 0.326075 J/mol. The preregistered 1 J/mol check supports
rounded table arithmetic only, and is not a measurement error or confidence bound.

Each result retains both mass boundaries. All consumed H2 and O2 total
0.01801528 kg/mol water, regardless of supply. With external oxygen, onboard
consumed H2 is 0.00201588 kg and the external O2 is 0.01599940 kg. The liquid
reference therefore gives about 3656.48 Wh/kg over all consumed reactants and
32676.80 Wh/kg over onboard consumed H2 alone; the gas reference gives 3524.51
and 31497.46 Wh/kg. The latter denominator visibly excludes oxygen and is not
installed storage-system specific energy. No tank, stack, thermal hardware,
air-processing, volume or dry mass is included. Water product mass is reported
in full, without assuming whether a consumer retains or expels it.

The [protocol](../../successors/standard-thermodynamics-v1/protocol.json),
[JSON Schema](../../successors/standard-thermodynamics-v1/schema.json),
[source/input freeze](../../successors/standard-thermodynamics-v1/freeze.json),
[four-output receipt](../../successors/standard-thermodynamics-v1/receipt.json)
and [verification](../../successors/standard-thermodynamics-v1/verification.json)
are canonical. The freeze precedes the first four stored outputs. All four
phase/supply slots completed without failure and replayed exactly. Eight focused
tests pass, including independent Fraction arithmetic, a separate Gibbs-column
check, mass/atom closure, phase identity, hostile caller Decimal contexts, input
immutability, source drift and unsupported-domain refusal. All 25 original pack
unit tests and `check_freeze()` pass. The new freeze also verifies 143 existing
source/evidence files, including the two prior successors, unchanged in place.

Consumers read an immutable payload JSON and pin its external byte SHA from the
receipt. They can independently recompute ΔH/ΔS/ΔG because every species ledger
row includes moles, molar mass, phase, Hf, S and source. No sibling Python import
is required. Supply tags distinguish onboard/external reactants; they grant no
mission, product-retention or storage-system assumption. Producer code imports
only the standard library and no portfolio consumer. A schema-valid payload is
still a declared reference calculation; consumers must verify its version,
hashes, phase, conditions, mass convention and numerical identities.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=successors/standard-thermodynamics-v1/src python3.12 -m unittest discover -s successors/standard-thermodynamics-v1/tests
PYTHONDONTWRITEBYTECODE=1 python3.12 successors/standard-thermodynamics-v1/scripts/study.py check-bindings
PYTHONDONTWRITEBYTECODE=1 python3.12 successors/standard-thermodynamics-v1/scripts/study.py replay
```

This reference supplies no delivered battery/fuel-cell efficiency, power,
kinetics, demonstrated reversible hardware, pack operating envelope, hydrogen
liquefaction/feed conditioning, actual-air composition or aircraft feasibility.
Thermoneutral voltage and enthalpy release are not interchangeable with available
electrical work. The old measured intake's duplicate-trace/contaminated-holdout
failure remains unchanged. A future device or mission study must own its
efficiency, storage/thermal hardware, pressure/temperature and mass trajectories.

Source export/fresh-install proof is not added in this turn. No installation,
large download, copied export, provider, hardware or publication was needed.
