# Model, scope and API

Last updated: 2026-11-02

This release answers EN-02's pack-accounting sensitivity question. It compares
two **invented parameter sets**, not two measured chemistries. No harmonized
manufacturer curves, specimen trajectories or laboratory calibration data have
been acquired. EN-02 section 8 permits this release with missing evidence
requirements published. All simulations require `sensitivity_study: true`.

## Boundaries and equations

Useful energy is delivered at the load-side DC bus. A positive `load_W` requests
discharge and a positive `charge_W` offers external charging power at that bus.
Both cannot be positive together. Rows are constant intervals in mission-relative
seconds from a declared origin, contiguous without gaps/overlaps. CSV has the
same columns and must be accompanied by the duty-cycle JSON metadata.

Cell energy is nominal V × Ah. Series/parallel topology scales energy, current,
voltage and resistance. Installed mass sums cells, enclosure, busbars,
protection, controls and thermal hardware. The external rectangular envelope
sets volume; m³ × 1000 = L. Additional installation clearance is a separate
constraint. Aircraft comparisons include all carried thermal hardware; the
initial stationary comparison also includes it. No external cooling is assumed.

`bookkeeping` uses constant voltage and zero resistance; `rint_thermal` adds
series resistance and an exact lumped thermal step. Both use the same current,
SOC, terminal-voltage and declared temperature limits. The second is a simple
equivalent circuit, not an electrochemical model. Higher-fidelity modeling is
deferred until reconstructable parameters/validation exist (EN-02 section 3).

With positive discharge current, terminal power is `V*I - R*I²`; charging
requires `V*abs(I) + R*I²`. SOC bookkeeping uses electrochemical power `V*I`.
Analytic current bounds enforce SOC and voltage; current is additionally
derated linearly below a declared reference temperature. No current flows
outside the assumed temperature envelope. Initial/end temperature breaches
are retained. Active cooling consumes auxiliary electricity and removes
`COP*aux_W` heat; this idealized constant-COP assumption is explicitly invented.
Requested auxiliaries receive available supply before useful load. Any unmet
auxiliary request makes the run infeasible. Idle auxiliaries draw stored energy.

Thermal capacity is total installed kg × assumed J/(kg K). A row's ohmic and
aging heat and ambient temperature are constant; thermal conductance yields an
analytic exponential response. Endpoints bound this lumped row temperature.
An overshoot makes the run infeasible. This says nothing about cell hot spots.

Calendar loss increments by rate × elapsed seconds; cycle loss by rate ×
absolute electrochemical throughput / (2 × nominal Wh). `additive` sums their
accumulated fractions; `maximum` takes the larger fraction as a declared
model-form sensitivity. Retained capacity is 1 minus combined loss. Initial
SOH must agree with those historical losses; elapsed age and throughput are
never reset. Capacity fade removes stored energy at the current SOC and is
reported as a separate loss. These invented linear laws support bookkeeping,
not a lifetime forecast. Minimum retained capacity is a matched task constraint.

Each row closes `input - useful_output - auxiliary - ohmic_loss - aging_loss
- change_in_stored_energy = 0`. Residual normalization is
`max(1 Wh, input + output + auxiliary + ohmic_loss + aging_loss)`.
Round-trip efficiency is reported only for a requested complete-cycle test with
matching initial/final SOC, SOH, temperature and stored energy, and nonzero
input/output. Otherwise its value is null with a reason. No initial-energy
depletion can masquerade as charging efficiency.

## Public records and behavior

`simulate(design, duty_cycle, initial_state)` validates units/version, provenance,
all numeric domains and chronology; returns state/trace, input hashes, physical
constraint violations, energy ledger, density and efficiency metrics. Malformed
records raise `ValueError`; feasible execution and physical feasibility are
separate. Hypothetical envelopes are marked modeled/evidence-limited.

`size(requirements, candidate_catalog)` runs every candidate on identical duty,
initial state, mass, pack/clearance volume, service, retention and interruption
constraints. It retains failures, selects minimum installed mass among feasible
packs and returns a two-density Pareto set. The conventional comparator selects
minimum mass by nominal usable energy and peak rated power before simulation.
Its failure remains a failure. No optimizer gets hidden extra service allowance.

`compare(protocol)` evaluates fixed designs on all registered scenarios with
the same constraints. It retains every attempted row and separates invalid
inputs, infeasible runs and feasible runs. No weighted feasibility score is
used. The study freezes a development-selected design before holdout evaluation;
all other holdout arms are descriptive. Correlated joint parameter corners and
model-form ablations are sensitivity ranges, never confidence intervals.

## Missing empirical evidence

Before chemistry or physical-envelope claims: acquire rights-cleared specimen
curves with uncertainty, identity/lot, temperature/rate, charge protocol,
cutoffs/rests and complete degradation history; calibrate on whole specimens;
hold out whole cells/lots/cycles/temperatures. Preregister separate voltage,
temperature, energy and degradation error tolerances from the intended use.
Block thermal claims if thermal validation fails even when energy closure passes.
The synthetic mission split checks software selection only; it has zero
independent measured specimens and cannot yield calibrated prediction intervals.
