# EN-02: installed pack accounting under invented duty cycles

Last updated: 2026-11-02

## Question and evidence boundary

How do cell ratings, installed overhead, operating limits and duty-cycle demand
change feasible pack sizing? This is EN-02's explicitly permitted
pack-accounting sensitivity release (source specification section 8).
Every parameter and mission is invented; there are zero measured specimens.
The result is a reproducible local SDK and conditional trade-space, not a
chemistry ranking, battery invention, lifetime forecast or certified envelope.

The catalog separates assumed parameters from an empty observed-values record.
Primary method references and their limited use are in
[`docs/provenance/README.md`](../docs/provenance/README.md). SAM's distinct calendar
and cycling mechanisms motivate explicit history accounting; neither SAM nor
PyBaMM supplies or validates the invented rates used here.

## Methods and comparators

The DC-bus boundary includes auxiliary electricity, all pack hardware mass,
external envelope and separate installation clearance. The transparent nominal
bookkeeping model is compared with a constant-voltage Rint equivalent circuit
and lumped thermal balance. There is no parameter-supported electrochemical
model. Equations, units and limitations are in
[`model.md`](../docs/references/model.md).

Twenty-four frozen packs span two hypothetical cell sets, three parallel
topologies, two cooling choices and two SOC windows, with a common 16-series
topology. Two pilot missions (eight attempts) precede five development and five
reserved complete mission groups. Reserved demands are 16% above the initial
1 kWh/pulse fixture magnitudes; development demands are 8% above them. All five
families are solar shifting, high-power pulse, continuous demand, cold operation
and operation at 0.80 initial modeled SOH. No externally supplied aircraft
mission or measured stationary load was available.

All arms receive the same task, initial state, service allowance, mass, volume
and retention constraints. The fixed reference is `A-p16-cool0-window0`.
Exhaustive dynamic sizing minimizes installed mass over the feasible set.
Conventional sizing selects by nominal usable energy and peak power, then
simulates that selection without forgiving its failures. Pareto membership uses
useful Wh/kg and Wh/L, only among feasible candidates. Every rejected candidate
is retained in the [816-row table](comparison.csv).

The grid contains 120 development rows, 120 reserved-profile rows, 480 model-form
and joint-corner rows, and 96 stress rows. There is no random sampling, physical
replication, p-value or calibrated interval. Whole mission IDs stay in one
partition; timesteps are never presented as independent observations. Public
synthetic recipes do not constitute a blinded empirical holdout.

## Findings

**H1, conditional accounting reversal.** Cell set A has nominal 300 Wh/kg;
set B has 225 Wh/kg. In the p8 uncooled development continuous case, useful
energy per installed mass is 56.90 Wh/kg for A and 77.47 Wh/kg for B. A's
assumed overhead is 59.54% of installed mass versus B's 26.54%. The ranking
reverses because of those invented overhead assumptions. The cells-only
ablation is diagnostic; it is not an operable pack.

**H2, duty-dependent sizing.** The minimum-mass reserved-profile pack is B-p8
for solar, continuous, cold and end-of-life duties, but B-p12 for the pulse.
The number of feasible catalog entries is respectively 24, 24, 24, 20 and 12
when ordered solar, continuous, cold, end-of-life and pulse. Conventional and
dynamic sizing select the same pack on these five fixtures: a valid null result
for added sizing complexity. The original stationary-versus-aircraft hypothesis
remains untested without an external flight trace and its matched requirements.

**H3, conditional sensitivity only.** Development selects B-p12 uncooled with
the wide SOC window before consulting reserved-profile outcomes. It meets all
five reserved tasks and yields 39.87% more useful Wh per installed kg than the
fixed reference. For equally served tasks this metric primarily reflects
installed mass: B-p12 is 19.06 kg and A-p16 is 26.66 kg. This is not a newly
measured storage improvement. The registered joint-corner means range from
36.60% to 43.03%; the 10% condition holds in every matched scenario and corner.
These are assumed joint sensitivities, not calibrated confidence bounds or
evidence of chemistry superiority. The corner called adverse increases A's
larger overhead more, so its relative effect is larger; the label describes
parameter directions, not a worst-case bound on the comparison.

The reserved-profile maximum modeled pack temperature is 26.72°C; active
cooling's 30°C threshold is never reached in those profiles. Adding its assumed
hardware mass does not improve useful density there. Bookkeeping and maximum
aging-combination ablations leave the selected density effect unchanged under
these short, fully served tasks; this does not show that losses or degradation
are negligible in a different application. Full-cycle efficiency is null for
the main missions because their terminal states are unmatched. Independent
known-current closed-cycle fixtures verify comparable efficiency separately.

## Failures, uncertainty and protocol deviations

All 816 main comparisons executed: 632 were feasible, 184 infeasible, zero had
invalid inputs. The four 24-arm stress blocks correctly reject temperature
outside the assumed envelope, 20× demand, SOH below 0.75, and a 1 L pack cap.
Some cases violate several constraints; these reasons are retained without
counting the attempt several times. The eight pilot attempts include one
infeasible pulse pack and remain outside the main denominator.

The initial protocol incorrectly counted `2 × 3 × 2 × 2` as 48 rather than 24,
and therefore expected 1,632 rows. The count assertion rejected that release.
Version 2 corrected the arithmetic; its verification then exposed incorrect
calls to the separately owned FND-01 API. Version 3 corrects that verification
and binds protocol/dependency files and arm identity explicitly. Both failures,
protocols, freezes and outputs remain in Git and the bounded archive folders.
The final verifier checks every numerical row and effect against v1: unchanged.
All later runs are openly declared exploratory replays of already observed
outcomes, not independent confirmations. The original pre-outcome code/freeze
history remains available. Human research review is deferred by user instruction.

The largest independent Decimal energy-ledger residual is `4.092728e-13`, below
the registered `0.001` normalized limit. This establishes numerical closure,
not voltage/thermal accuracy. Twenty-five T2 tests include independently
calculated current, losses, thermal response, efficiency and seeded limit
violations. Thirty-one FND-01 records pass structure, semantics, byte integrity
and result/experiment association checks; modified payloads, counts and arm IDs
are rejected. Table and figure are exactly reproducible.

The v3 main execution took about 1.94 s wall time and 1.93 s CPU time on the
recorded Python 3.12.14 runtime. This is one local observation, not a performance
benchmark. Provider calls and purchased spend are zero. Energy use and human
labor duration were not measured. Storage Guard refused a 4 GiB operation;
the implementation used small source files and existing read-only validator
dependencies, with no install, build, new environment or database.

## Applicability and missing evidence

Linear calendar/cycle loss is an assumed model-form exercise. For example, the
0.80 SOH fixture encodes 2e9 seconds of invented calendar history under its
chosen rate; this is about 63 years of fictional age, not a lifetime prediction.
Lumped temperature cannot exclude hot spots. Cold limits, COP, resistance,
overheads and SOC windows have no measured uncertainty distribution.

Before an empirical release, acquire rights-cleared specimen/lot curves and
test conditions, define intended-use error limits before calibration, hold out
whole specimens and temperatures, independently validate voltage, thermal,
delivered-energy and degradation errors, then freeze a new empirical study.
No chemistry, thermal-safe-operation, physical fabrication or flight permission
is established here. The [consumer envelope](../results/envelope.json) carries
these limitations and parameter identities. Other portfolio repos were untouched.

## Reproduction

```sh
PYTHONPATH=src python3.12 -m storage_density demo
PYTHONPATH=src python3.12 -m unittest discover -s tests/unit
PYTHONPATH=src:. python3.12 scripts/study.py replay
PYTHONPATH=src:. python3.12 scripts/render_report.py
```

For the complete offline contract check, start from a [checkout of the frozen revision](../docs/runbooks/frozen-replay.md) with the required adjacent contract owner. Set `EN02_VALIDATOR_SITE` to an existing
compatible site-packages folder containing the recorded FND-01 dependencies:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="src:.:../research-contracts/src:$EN02_VALIDATOR_SITE" python3.12 scripts/verify.py
python3.12 scripts/check_source_export.py --contracts-repo ../research-contracts --dependency-site "$EN02_VALIDATOR_SITE" --receipt docs/results/2026/11-02/source-export.json
```

The second command exports committed sources into a bounded temporary directory,
denies Python networking, verifies without Git or the original checkout and
removes that directory. It reuses existing dependencies and is not a fresh install.
