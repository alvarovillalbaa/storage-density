# Pure ideal-gas reaction thermodynamics v1

This isolated EN02 producer extends the retained298.15K reference to one common
temperature500–1000K and explicit pure ideal-gas reservoir pressures. It answers
how temperature and pressure activities change gross reversible work, entropy
and heat for `H2(g)+0.5O2(g)→H2O(g)`. It supplies no fuel-cell performance,
installed storage density, gasfeed preparation or physical operating authority.
Original pack, chemistry, measured-intake and standard-state studies stay intact.

The [selected reference card](reference.json) transcribes primary NIST WebBook
[hydrogen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C1333740&Type=JANAFG&Table=on),
[oxygen](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Type=JANAFG&Table=on) and
[gas-water](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Type=JANAFG&Table=on)
Shomate coefficients. The WebBook gas-entropy convention is1bar=100000Pa, not
1atmosphere. Constants follow the exactSI definitions in the
[NIST constants listing](https://physics.nist.gov/cuu/Constants/Table/allascii.txt):
`R=N_A*k_B=8.31446261815324 J/(mol K)` and
`F=N_A*e=96485.3321233100184 C/mol`. The
[source audit](source-audit.json) records units, fit dates, selected facts and
bounded failed web requests. Direct IUPAC403 was not bypassed. No FEASST source,
bulk page/PDF/database copy or blanket open-license assertion is used; NIST SRD
compilation copyright is acknowledged.

The common domain is narrower than any one species' fit. H2 uses its298–1000K
branch including1000. O2 uses100–700 below700 and700–2000 at700 and above.
Gas water uses500–1700K. Inputs outside the common500–1000K interval refuse.
Both O2 fits are evaluated at700 for a separate diagnostic, retaining the
unshifted coefficient mismatch. It is no physical discontinuity or uncertainty
estimate. No water-gas polynomial is evaluated at298.15K or silently joined to
the older JANAF table.

For `t=T/1000`, WebBook's heat capacity is inJ/(mol K), its published enthalpy
increment in kJ/mol and entropy inJ/(mol K). Each species retains
`h_reference_298=1000*H_coefficient` and
`h(T)=h_reference_298+1000*published_increment`. In particular water's fit anchor
is−241826.4J/mol, separate from the older JANAF−241826J/mol and rounded WebBook
summary rows. Elemental H2/O2 sensible enthalpies atT remain positive; they are
not reset tozero or mislabeled formation enthalpies atT.

Each species has its own pressure10000–1000000Pa, with `a_i=p_i/p0`:

- `s_actual=s_standard−R*ln(a_i)` and `mu_i=h_i−T*s_actual_i`.
- Products have positive stoichiometric coefficients: `nu=(-1,-0.5,+1)`.
- `deltaH=sum(nu*h)`, `deltaS=sum(nu*s_actual)`, `deltaG=deltaH−T*deltaS`.
- Pressure changes `deltaG` by `R*T*sum(nu*ln(a))` and changes entropy as well;
  ideal-gas enthalpy is pressure-independent.
- Reversible work is `−deltaG`, heat rejected is `−T*deltaS`, and their sum is
  `−deltaH`. Signs are retained without clipping. Reversible/thermoneutral
  voltages divide `−deltaG`/`−deltaH` by exactly`2F`.

These are formal pure-ideal-gas reservoir reference states, not an assertion of
real-gas accuracy, phase stability, equilibrium composition or feasible hardware
throughout the pressure range. Air/inerts, fugacity, liquid/two-phase water,
kinetics, temperature gradients and cryogenic feeds are excluded. Each state
uses one commonT; no298K feed-heating or product-cooling path is modeled.

Mass counts all consumed reactants:2.01588g H2 plus15.99940g O2 yields18.01528g
water exactly under the declared WebBook H2/O2 mass convention. The independently
rounded18.0153g/mol water header is not substituted. These are neither installed
system masses nor an onboard-only density; no reactant supply or product
retention assumption is inferred.

The [protocol](protocol.json) fixes18cases: temperatures500/700/1000K crossed
with reference, all-low, all-high, H2-high, O2-high and water-high pressure
profiles. The [schema](schema.json) defines individual immutable payloads.
Semantic validation independently enforces temperatures, pressures, units,
phase, reaction/mass/electron basis and source identity. Every payload includes
three complete species ledgers, chosen coefficients and branch-record hash,
Cp, fixed298 enthalpy reference, sensible increment, h(T), standard/actual
entropy, activity and chemical potential. Consumers pin exact raw JSON bytes
and source contracts, recompute the data and import no producer Python module.
`payload_id` is the canonical SHA excluding itself, not a raw-file hash.

The public `request(T_string,profile)` creates explicit inputs and
`calculate(request)` returns decimal-string data. Computation uses a fully
specified private70digit Decimal context; caller precision, rounding, exponent
limits and traps cannot alter it. Cached import-time implementation SHA and
fixed card SHA refuse file drift. Numerical digits and source hashes are not
empirical uncertainty or provenance authentication.

Run focused development checks from the owning repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python3.12 -m unittest discover -s successors/gas-thermodynamics-v1/tests -v
```

`examples/*.unit.json` are two exposed software fixtures, not a registered
18output capture or blinded scientific confirmation; metadata and raw hashes
are in [unit-fixtures.json](examples/unit-fixtures.json). The
development checkpoint records these tests and the unchanged original25tests.
No model code is copied between owners. Existing compatible validation tooling
is used read-only, without dependency/environment installation.

Only after coordinated producer/AE03 source review and authorization:

```sh
PYTHONDONTWRITEBYTECODE=1 python3.12 successors/gas-thermodynamics-v1/scripts/study.py freeze
PYTHONDONTWRITEBYTECODE=1 python3.12 successors/gas-thermodynamics-v1/scripts/study.py run
PYTHONDONTWRITEBYTECODE=1 python3.12 successors/gas-thermodynamics-v1/scripts/study.py replay
```

Sealing includes every new scientific file, fixture and development record and
explicit prior freezes/evidence. Living owner/root navigation is excluded.
The driver writes each of18payloads and FND sidecars once, retains every failure,
and publishes exact hashes in `results/receipt.json`; input registration for the
independent consumer follows first producer capture. No outcome-driven tuning,
retry, substituted case or erased first result is permitted. Copied source-export
and fresh-install proofs remain behind Storage Guard.

AE03's separate sameT pressure-conditioning question must compare gross work
with signed reversible feed compression and product expansion over identical
reference-pressure endpoints. An apparent pressure gain is no free system-work
improvement. Hypothetical irreversible compression and expansion require
direction-specific efficiencies; this producer assumes none. Temperature/phase
change, actual-air processing, stack/shaft performance and installation remain
separate future models with their own evidence requirements.
