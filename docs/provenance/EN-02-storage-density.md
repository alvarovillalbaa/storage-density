# EN-02 — Usable storage energy per mass and volume

| Field | Specification |
|---|---|
| Proposed repository | `storage-density` |
| Status | Research specification; proposed, unexecuted |
| Source intent | “Solar energy harnessing”: lighter and smaller batteries with greater storage efficiency |
| Primary output | Duty-cycle-aware battery/pack comparison engine, evidence catalog, and thesis |
| Required portfolio contract | FND-01 `research-contracts` schemas |
| Independent user | Battery-system designer comparing feasible storage architectures |

## 1. Research question and boundaries

How much useful energy can a storage system deliver for a specified mission, mass, volume, operating temperature, power requirement, and lifetime objective? The source combines different concepts that this project must measure separately: specific energy in Wh/kg, volumetric energy density in Wh/L, round-trip energy efficiency, power capability, and retained capacity over time. No single “storage efficiency” score should conceal these tradeoffs.

The initial thesis evaluates existing parameterized battery and pack architectures. It is not a claim to invent a battery chemistry. A novel chemistry can enter only as a separately labelled, evidence-supported candidate or a hypothetical sensitivity envelope. Candidate data must specify whether the reported mass and volume describe active material, cell, module, pack, or installation. A cell rating cannot be presented as pack performance.

Official SAM documentation describes battery performance and degradation models, including calendar and cycling effects. PyBaMM provides several electrochemical and equivalent-circuit model families. They are candidate implementations for different fidelity levels; choosing one does not establish validity for an arbitrary chemistry or duty cycle. [E-S05](https://samrepo.nlr.gov/help/battery_storage.html) [E-S06](https://samrepo.nlr.gov/help/battery_life.html) [E-S07](https://docs.pybamm.org/en/v25.4.0/source/api/models/)

## 2. Research hypotheses and useful outcomes

- **H1, pack accounting:** the ranking by nominal cell Wh/kg differs from the ranking by useful mission energy per installed system mass once enclosure, interconnects, controls, thermal management, usable state-of-charge window, and power limits are included. A preserved ranking is a valid null result.
- **H2, application dependence:** a design that dominates on a stationary solar-storage duty cycle need not dominate on an aircraft mission profile. Compare task-specific feasible sets rather than pooling both applications into one score.
- **H3, improvement:** a feasible candidate achieves at least **10% greater useful energy per system mass** than the registered reference while meeting the same volume, power, temperature, and lifetime constraints. This is a proposed research target, not a known capability or approval gate for physical deployment.

Primary outputs are Pareto fronts, constraint-feasibility maps, calibrated prediction intervals where calibration data exist, and a transparent explanation of which mass/volume terms determine the ranking. A negative result that rules out a proposed architecture within the tested envelope is a valuable completed thesis.

## 3. Model hierarchy and system accounting

Use a staged model hierarchy. A first-order energy/power bookkeeping model supports transparent screening. An equivalent-circuit/thermal model supports transient duty cycles and losses. A higher-fidelity electrochemical model is used for selected cases only when parameter support exists. Report model disagreement; do not replace missing validation with increasingly complex simulation.

Define useful discharge energy at the load-side DC bus or AC connection point, selected explicitly per application. Include auxiliary energy drawn within that boundary. Report nominal stored energy separately. For each complete charge/discharge test, record initial and final state of charge, temperature, state of health, and equilibration conditions. Round-trip efficiency is comparable only when the stored-energy change is negligible or explicitly corrected; a run that ends with a depleted battery cannot appear more efficient by consuming initial stored energy.

System mass includes cells, enclosure, busbars, protection, control electronics, and onboard thermal-management hardware. Volume includes the occupied external pack envelope; installation clearance is an additional field. Electricity used by a stationary cooling plant is included in energy accounting even when its mass is outside the selected pack boundary. For an aircraft scenario, all carried cooling and containment mass belongs inside the aircraft system boundary. Do not credit stationary infrastructure as weightless onboard support.

Proposed comparison families are two independently documented lithium-ion parameter sets and one alternative chemistry or architecture only if its evidence is adequate. The exact chemistry set is an intake decision. Matching published ratings from different temperatures or discharge rates is insufficient evidence for a fair comparison. If harmonized parameters are unavailable, compare ranges and state the limitation rather than manufacturing precise rankings.

## 4. Scenarios, inputs, and outputs

The initial scenario set covers solar shifting, high-power pulses, continuous mission demand, cold-start derating, and end-of-life operation. Scenario magnitudes remain configuration inputs. Adopt a proposed normalized reference of **1 kWh useful discharge** for stationary design comparisons and an externally supplied flight power trace for aircraft comparisons; neither is asserted to be an application requirement.

| Artifact | Required fields and units |
|---|---|
| `StorageDesign` | Chemistry/model identity; parameter provenance; cell topology; masses kg; external dimensions m; rated energy Wh; voltage V; current A; cooling model; allowable operating envelope |
| `DutyCycle` | UTC or mission-relative time with declared origin; duration s; requested load/charge power W; ambient temperature °C; allowed service interruption; source artifact |
| `StorageState` | State of charge fraction; state of health definition/fraction; temperature °C; terminal voltage V; cumulative throughput Wh; elapsed calendar time s |
| `StorageTrace` | Requested/delivered power W; cell/pack temperatures; losses W; charge/discharge limits; violations; auxiliary power; model status |
| `StorageComparison` | Usable Wh/kg and Wh/L; full-cycle efficiency; delivered energy; unmet demand; maximum temperatures; lifetime assumptions; uncertainty; feasible-set membership |

All density calculations use the declared system mass and envelope volume. Convert m³ to L explicitly. Reject zero/negative denominators, missing evidence for temperature limits, and unsupported extrapolation unless the experiment is explicitly a sensitivity study. Reject simultaneous charge/discharge decisions in the simplified dispatch model; any physical recirculating-power effect must be represented as its own explained architecture.

Proposed APIs are `simulate(design, duty_cycle, initial_state)`, `size(requirements, candidate_catalog)`, and `compare(protocol)`. A local, public synthetic fixture provides a complete offline demonstration. Each result must retain the source parameter set and its immutable identifier.

## 5. Evidence collection and experiment design

Assemble a candidate catalog from primary manufacturer measurements, openly licensed laboratory datasets, and original papers whose test conditions can be reconstructed. This specification does not assert that any particular dataset has already been acquired. Record usage rights, sensor uncertainty, test temperature, charge protocol, cutoffs, rest periods, and sample identity. Where only a datasheet rating exists, use it as a bound or prior assumption, not a validated full discharge curve.

Calibrate using designated cells and duty cycles; hold out other cells, cycles, temperatures, and, where available, production lots. Randomly splitting timesteps from the same cell trajectory is disallowed as the primary validation split. Separate interpolation within a validated operating envelope from extrapolation beyond it. Preserve degradation history; repeated resets of state of health cannot support a lifetime claim.

Run mass/volume accounting ablations before optimization. Then vary usable state-of-charge range, cooling strategy, topology, and duty-cycle intensity within evidenced operating limits. Freeze optimizer settings and search budget; compare against a fixed reference pack and a conventional constrained sizing baseline. A candidate chosen after searching many configurations requires a held-out evaluation with the chosen configuration frozen.

For lifetime analysis, distinguish elapsed calendar aging from cycle-related degradation and specify the combination model. Report model-form sensitivity rather than silently selecting the most favorable life model. Never multiply a short-life laboratory result into a decades-long lifetime projection without explicit extrapolation uncertainty. A simulated cycle is not an independent physical specimen.

## 6. Metrics, acceptance, and uncertainty

Primary metric: useful energy delivered over the registered duty cycle divided by total system mass, conditional on meeting all service and operating constraints. Secondary metrics: useful Wh/L, peak and sustained W/kg, unmet load Wh, full-cycle efficiency, temperature excursion, modeled retention, and computation time. Report feasible and infeasible candidates separately; infeasibility cannot be hidden inside an arbitrary weighted score.

Proposed implementation gates are **less than 0.1% normalized energy-accounting residual** on deterministic fixtures and exact detection of seeded limit violations. The denominator is `max(1 Wh, sum of absolute boundary-energy transfers)` and the residual includes the change in stored energy. These numbers are engineering QA targets, not statements of physical model accuracy.

Empirical error thresholds must be preregistered from the intended use and measurement uncertainty before calibration is finalized. Report voltage, temperature, delivered-energy, and degradation errors independently. A model can pass the energy target while failing thermal prediction; that failure must block a thermal-feasibility claim. Lumped pack-temperature results do not establish absence of cell-level hot spots.

Propagate correlated uncertainty in parameter fits, overhead mass, usable operating range, and thermal conditions. Report confidence or credible intervals only with their construction stated. Use specimen-level resampling where measured specimens exist; use parameter sensitivity or model ensembles where they do not. A design is robustly superior only if its improvement remains meaningful under preregistered uncertainty and matched constraints.

**Completion gate:** a versioned evidence catalog, reproducible model hierarchy, fair comparison, failure analysis, and thesis. Meeting H3 is not required for project completion. Any “safe operating envelope” exported by this project must be labelled a **modeled/evidence-limited envelope**, not a certification or a permission to conduct hazardous battery experiments.

## 7. Cross-repository reuse and product boundary

The independent product is a local battery sizing and evidence-comparison SDK. It accepts ordinary tabular duty cycles and JSON configuration; no other research project must run for its example or baseline to work. FND-01 schema compatibility is required; FND-02 `decision-runtime` is optional for investigating AI-assisted parameter selection, with deterministic validation before simulation.

EN-01 `solar-capture` can provide charging traces. EN-03 `energy-orchestration` can consume operating limits and degradation-aware surrogate models. AE-01 `sensing-aircraft`, AE-02 `civilian-air-taxi`, and AE-03 `propulsion-architectures` can supply mission loads and consume mass/energy feasibility envelopes. AE-05 `propulsion-durability` can consume degradation artifacts. AI-03 `data-feedback` can curate parameter evidence, and AI-02 `factuality-uncertainty` can audit extrapolation claims. These are versioned artifact exchanges, not mutually recursive package dependencies.

## 8. Repository and executable backlog

Proposed layout: `src/storage_density/{catalog,models,sizing,accounting,uncertainty}/`, `configs/`, `data/manifests/`, `tests/fixtures/`, `experiments/`, `reports/`, and `thesis/`. Parameter sets carry licenses and references. Store observed and modeled values in distinct fields.

| Task | Output | Acceptance evidence |
|---|---|---|
| EN-02-T01 | Application and boundary record | Mass, volume, energy, power, life, and temperature definitions frozen |
| EN-02-T02 | Evidence catalog and exclusions | Every candidate has source/test conditions or explicit hypothetical status |
| EN-02-T03 | Baseline accounting and simulator | Energy residual, units, and constraint tests pass |
| EN-02-T04 | Calibration and holdout protocol | Specimen/group separation and extrapolation limits documented |
| EN-02-T05 | Constrained sizing and ablations | Identical task constraints and retained failed candidates |
| EN-02-T06 | Pareto analysis and thesis | Uncertainty, null findings, external validity, and reproduction recipe reviewed |

Advance from catalog sufficiency to validated baseline, then frozen comparison, then thesis review. If data cannot support comparative chemistry claims, narrow the release to pack-accounting sensitivity and publish the missing evidence requirements. Hardware fabrication, cell abuse testing, and flight integration are outside this research-specification deliverable.

## 9. Evidence register

Source intent: [Notion eng-research](https://app.notion.com/p/402a1ee8bd068049accae3dcf68095ae), accessed 2026-10-28. E-S05–E-S07 were opened on that date. Their software/model descriptions support candidate methodology; they do not validate this project's future parameters or establish a storage improvement.
