# Exact charge matching at the next Hakadi string counts

The two counts above each earlier half-window minimum fail
to reach the TalTech power floor with exact current agreement
over all four 2.5-second quarters. The four per-cell voltage
caps and the 912.733498 W pack-terminal requirement are those
of the same 100-run dispatch witness.
[Earlier quarter bounds](hakadi-charge-quarter-window-findings.md) ·
[Hakadi trace archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[TalTech dataset](https://data.taltech.ee/records/6hayh-x0h25)

| Per-cell charge cap | Earlier half-window minimum | Newly excluded strings | Pairs reaching exact algebra at the larger count | Necessary strings |
|---:|---:|---:|---:|---:|
| 4.0227 V | 82 | 83 and 84 | 8 | At least 85 |
| 4.0650 V | 81 | 82 and 83 | 12 | At least 84 |
| 4.0704 V | 81 | 82 and 83 | 12 | At least 84 |
| 4.1000 V | 80 | 81 and 82 | 4 | At least 83 |

Each parallel string consists of two series cells. The scan
uses 203,746 samples from both cells across four recorded
recharge phases. Across the four caps it examines 3,610,288
start-piece pairs whose ten-second mean current ranges
overlap and whose summed power upper bound reaches the lower
of the two per-string floors. Interval screening leaves 36
pairs. Each produces a full-rank system in the two normalized
start coordinates and their squares. The exact solution for
each system fails at least one of the coordinate, square or
power requirements. All eight count decisions close.
[Exact results](../../../../successors/hakadi-charge-quarter-exact-v1/results/study.json)

The isolated replay reproduces the captured result byte for
byte. The audit rereads literal source rows, integrates power
with exact Simpson quadrature, reconstructs the quadratic
quarter currents from three points and reverses the overlap
sweep. Both executions use the sealed source files without
repository history, network or write access.
[Frozen method](../../../../successors/hakadi-charge-quarter-exact-v1/README.md) ·
[Verification](hakadi-charge-quarter-exact-verification.json) ·
[First receipt write](hakadi-charge-quarter-exact-verification-first-attempt.json) ·
[Verification runner](../../../../tools/verify_hakadi_quarter_exact.py)

These are necessary counts for exact equality in the declared
piecewise-linear archive. The first sufficient count, calibrated
measurement uncertainty and synchronized recharge throughout
the dispatch stock trajectory remain open.
[EN-03 sizing comparison](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-quarter-exact-sizing.md)
