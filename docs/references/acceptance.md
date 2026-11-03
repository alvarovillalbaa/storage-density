# EN-02 development acceptance map

Last updated: 2026-11-02

The delivered scope is the source-permitted pack-accounting sensitivity release
(EN-02 section 8). Empirical chemistry/physical validation is not claimed.

| Requirement | Authoritative evidence |
|---|---|
| T01 application and boundaries | `model.md`, protocol: installed component mass, external volume/clearance, DC bus, nominal/useful energy, current/power, temperature, SOH history |
| T02 catalog and exclusions | `configs/catalog.json`, `data/manifests/catalog.json`: 24 designs, two explicitly hypothetical parameter sets, empty observed fields, source/rights/conditions and missing measurements |
| T03 simulator/accounting | `src/storage_density/model.py`, 25 T2 tests; independent V/I/R, thermal and Decimal energy references; all seeded operating limits retained |
| Accounting QA <0.1% | Verifier recomputes all 816 main ledgers with Decimal; actual maximum normalized residual `4.092728e-13` |
| T04 calibration/holdout policy | `model.md`, manifest and protocol: no measured calibration; preregister independent voltage/thermal/energy/degradation tolerances and split whole specimens/lots/temperatures before empirical use |
| T05 constrained sizing/ablations | `size`, `compare`, 24-design factorial, fixed reference, conventional nominal sizing, cells-only diagnostic, ideal/Rint, aging-combination and joint-corner sensitivities; failed candidates retained |
| T06 Pareto/thesis/failure analysis | `reports/comparison.csv`, `reports/pareto.svg`, `reports/thesis.md`: complete counts, conditional/null findings, no chemistry superiority, explicit applicability; human research review deferred by user |
| Named public records/APIs | StorageDesign/DutyCycle/StorageState inputs, StorageTrace/StorageComparison outputs; `simulate`, `size`, `compare`; strict versions/units/chronology, JSON CLI and CSV import |
| Density and volume rules | Installed cell+hardware kg, external m³ converted to L, clearance separately constrained; zero denominators and impossible cell volume rejected |
| Service and operating limits | Simultaneous charge/discharge rejected; current/voltage/SOC/cold/thermal limits; unmet load/auxiliary and interruptions retained; infeasible pairs suppress primary estimates |
| Cycle/degradation rules | Comparable round-trip metric requires matched energy/SOC/SOH/temperature and full-cycle intent; separate calendar/cycle losses, retained age/throughput, aging-energy loss and model-form sensitivity |
| Protocol, budget and complete ledger | Original pre-outcome source/freeze in Git; v1/v2 failure evidence retained, v3 replay declared; 8 pilot + 816 main attempts, no provider calls or spend; exact numerical preservation across versions |
| Uncertainty and hypotheses | Joint correlated assumptions, no fabricated confidence intervals; synthetic H1 reversal and H3 condition; H2 physical aircraft comparison untested; zero measured specimens |
| Standalone SDK/demonstration | Standard library only, no services or other project needed for `demo`; CLI JSON, tabular CSV and immutable input hashes; no dependency installation required |
| FND-01 and artifact exchange | 31 envelopes and raw-byte hashes, protocol/dependency bindings, result/arm association and tamper rejection; `results/envelope.json` labels assumed operating limits and lineage |
| Reproducibility and proof limits | Local exact replay and gitless/network-disabled source export; receipts under `docs/results/2026/11-02/`; no fresh-install, hosted CI or empirical claim |
| G0–G5 for the permitted sensitivity release | Scope, synthetic rights, executable baseline, separate pilot, frozen sources/protocol, complete comparisons, reproducible report and artifacts; independent human research review waived/deferred |
| G6 hardware/product qualification | Outside this release; no fabrication, hazardous tests, actuation, deployment or aircraft integration |

Archived contracts describe their original paths in historical Git revisions;
the current `results/contracts/` directory owns the valid exchange. Current
publication state is recorded in `../release-status.json`. The next scientific
action is acquiring permitted whole-specimen validation data, not operating a
battery from the hypothetical envelope.
