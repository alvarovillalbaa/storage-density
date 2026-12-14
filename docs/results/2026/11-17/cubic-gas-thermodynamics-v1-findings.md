# Common cubic residuals for the chemical reference

The [new EN-02 producer](../../../../successors/cubic-gas-thermodynamics-v1/README.md)
adds original pure-fluid Peng–Robinson residuals to the existing NIST molar
H2/O2/H2O ideal chemical ledger. All18 reused reaction conditions and nine water
comparisons were retained without failure. This closes a consistent reference
calculation; physical accuracy, storage improvement and propulsion performance
remain unestablished.

For the all-high profile, all three pure reservoirs have pressure1MPa:

| Temperature K | PR reversible work J/mol H2 | Change from ideal J/mol H2 | Relative change |
|---|---:|---:|---:|
| 500 | 224009.519020 | +172.467606 | +0.077051% |
| 700 | 215609.220886 | +96.089816 | +0.044587% |
| 1000 | 202211.149671 | +48.374039 | +0.023928% |

Across all18 conditions the shift ranges from+0.484420 to+172.467606J/mol H2.
These are changes in gross reversible chemical work. Feed preparation,
conditioning losses, product handling, installed mass/volume and device
efficiency are absent; a positive shift is no demonstrated system improvement.
The prior ideal-gas propulsion consumer has not consumed this PR stage.

The water comparison at1MPa shows model-form disagreement:

| Temperature K | Z, PR | Z, IF97 | PR minus IF97, g_res/(RT) |
|---|---:|---:|---:|
| 500 | 0.96102994 | 0.95607497 | +0.00389231 |
| 700 | 0.98671091 | 0.98872427 | -0.00203560 |
| 1000 | 0.99691922 | 0.99743299 | -0.00052547 |

The comparison uses each formulation's own dimensionless residuals and gas
constant. IF97 absolute mass-specific h/g/s never enter the NIST chemical
reference; CoolProp's ideal reference terms and molar masses are unused.
Water association, broad hydrogen accuracy and empirical error are not resolved
by agreement between two implementations of PR. The spread is no calibrated
uncertainty interval. The already exposed18/9 conditions are reused, with no
claim of new independent physical confirmation.

The [first primary report](../../../../successors/cubic-gas-thermodynamics-v1/results/study.json)
contains27 unique species states with all physical PR roots and stable-vapor
admission. The [independent report](../../../../successors/cubic-gas-thermodynamics-v1/results/independent.json)
passes1044 numerical checks using physical-volume roots, pressure integration,
implicit temperature derivatives and a Helmholtz phase comparison. Maximum
normalized16-to32 quadrature refinement is2.3961e-48. That is arithmetic agreement,
not physical precision. Both complete report byte streams replay exactly on
existing Python3.12.14 and3.11.16.

The [replay and forgery receipt](cubic-gas-replay-and-forgeries.json) retains five
authored denials; [exact perturbation checks](cubic-gas-exact-perturbations.json)
also enforce the registered exact+1 numeric changes after clarifying rounding
in the earlier forged strings. The [FND receipt](cubic-gas-fnd.json) records one
envelope and three integrity/schema denials on existing Python3.12 only.
FND checks no thermodynamics. The old owner verifier passes25 tests, all824
pilot/main attempts,816 independent ledgers and31 original FND envelopes.

The [prefreeze development record](../../../../successors/cubic-gas-thermodynamics-v1/development.json)
preserves a test-context failure and a strict source-transcription denial.
Both were corrected before registered PR evaluation; no frozen scientific
source or first outcome was changed. The freeze binds13 local files and23
upstream raw files. [Canonical owner verification](cubic-gas-thermodynamics-v1-verification.json)
records hashes, checks and preservation.

Storage Guard measured10.9GiB free against34GiB required, so this increment used
small standard-library files and existing runtimes. No installation, environment,
source export, branch, commit, push or PR was created. Existing protocols and
first outcomes remain intact. The next bounded question is matched pressure
conditioning of this coherent PR reference in the independent AE03 consumer;
mixtures, kinetics, thermal preparation and hardware qualification require
separate evidence.
