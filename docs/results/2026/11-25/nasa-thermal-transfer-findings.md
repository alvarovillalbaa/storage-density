# Thermal prediction transfers asymmetrically between NASA test conditions

Fitting the heating-and-loss model on other cells of the same
condition improves on temperature persistence in **all eight**
target cells. Fitting on the 4°C constant-current cells and
evaluating on the 24°C pulsed-current cells increases error in all
four targets. The average of the four cell-level RMSEs rises from
**1.885 K** with same-condition calibration to **15.856 K** with
opposite-condition calibration.
[NASA source data](https://catalog.data.gov/dataset/li-ion-battery-aging-datasets) ·
[Frozen protocol](../../../../successors/nasa-thermal-transfer-v1/protocol.json)

| Target condition | Calibration | Persistence (K) | Heating only (K) | Heating with loss (K) |
| --- | --- | ---: | ---: | ---: |
| 24°C pulsed current | Same condition, other cells | 6.953 | 4.516 | 1.885 |
| 24°C pulsed current | Opposite condition | 6.953 | 17.711 | 15.856 |
| 4°C constant current | Same condition, other cells | 3.758 | 1.687 | 1.669 |
| 4°C constant current | Opposite condition | 3.758 | 3.074 | 3.279 |

The table averages each group's four cell-level macro RMSEs.
Within a cell, the macro RMSE gives equal weight to discharges.
The warm-to-cold transfer still improves on persistence in every
cold cell. The heating-only baseline beats the transferred
heating-and-loss model in all four of those cells.

With same-condition calibration, the heating-and-loss model
beats heating alone on three of the four warm cells and one of
the four cold cells. In the warm target B0028, heating alone
reaches 2.103 K versus 2.559 K with heat loss. The largest absolute
error for the cold-to-warm heating-and-loss transfer reaches
32.327 K on B0025.

## Source and model boundary

Each replay uses the cell's initial measured temperature, the
reported ambient temperature and the recorded current at the
start of each sample interval. The model carries temperature
forward recursively. Subsequent temperature is used for scoring.
The finite time constant was selected from five registered values,
with 1,600 s selected in 15 of 16 fits. A cold-cell fit selected
6,400 s, the upper edge of the registered grid.

The comparison retains eight cells, 400 discharges and 163,428
recorded samples from the two existing NASA archives. The data
were exposed in earlier voltage studies. Ambient conditions,
loading profiles, cutoff voltages and cell histories differ
together. The fitted coefficients describe sensor-temperature
behavior under those combined differences. Heat capacity,
resistance, chemistry-specific behavior
and qualification of pack-level thermal limits remain open.

## Verification

The separate scalar reader and Decimal56 recurrence check
96 fit candidates and 978,168 nonanchor forecast comparisons.
They share the archived sources and bounded MAT container parser.
The complete experiment replays byte for byte on Python 3.11 and
3.12.

[Exact study](../../../../successors/nasa-thermal-transfer-v1/results/study.json) ·
[Independent numerical audit](../../../../successors/nasa-thermal-transfer-v1/results/audit.json) ·
[Verification](nasa-thermal-transfer-verification.json)
