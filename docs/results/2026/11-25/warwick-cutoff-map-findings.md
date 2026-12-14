# Calibration assumptions determine where the Warwick transfer error keeps its sign

In the Warwick LG M50 measurements, the first-cycle forecast transferred
from 1C to 2C underestimates cold energy for every pairing near 2.7 V and
overestimates it above 2.914 V at 0 °C and 2.933 V at 10 °C. Shared ±25 mV
cutoff offsets preserve substantial intervals of common sign. With four
independent offsets, no 1 mV bin certifies either sign across all 16
pairings at either cold setpoint. [Warwick archive](https://zenodo.org/records/4864437)

## Certified cutoff ranges

All entries are in volts. A negative error is an underestimate of measured
2C energy. For the positive and negative columns, the sign holds for every
cutoff in the listed interval and every permitted offset and repeat choice
in all 16 pairings. For the last column, at each listed cutoff every pair
admits both strict signs under its own allowed choices. These choices may
differ across pairs.

| Cold setpoint | Offset and repeat scenario | All negative | All positive | Both signs in every pair |
| ---: | --- | --- | --- | --- |
| 0 °C | Nominal | 2.700–2.726 | 2.914–3.200 | None certified |
| 0 °C | Shared offset | 2.700–2.701 | 2.939–3.200 | None certified |
| 0 °C | Independent offsets | None certified | None certified | 2.806–2.898 and 3.079–3.200 |
| 0 °C | Independent offsets and repeats | None certified | None certified | 2.771–2.924 and 3.062–3.200 |
| 10 °C | Nominal | 2.700–2.835 | 2.933–3.200 | None certified |
| 10 °C | Shared offset | 2.700–2.810 | 2.958–3.200 | None certified |
| 10 °C | Independent offsets | None certified | None certified | 2.773–3.200 |
| 10 °C | Independent offsets and repeats | None certified | None certified | 2.700–3.200 |

At 3.0 V and 0 °C, the shared-offset model certifies an overestimate
for all 16 pairs. Independent first-cycle offsets leave three pairs
strictly positive and allow both signs in the other 13. With independent
repeat choice, two remain positive, 13 admit both signs and one is
unresolved. At 10 °C all 16 pairs admit both signs at 3.0 V under
independent offsets even with the repeat held fixed.

The nominal map also certifies opposite signs among different pairs at
every cutoff from 2.733 to 2.908 V at 0 °C and from 2.841 to 2.925 V at
10 °C. A single crossover voltage would conceal this specimen variation.
The continuous ranges certify signs wherever stated. The computation
leaves unresolved bins at 1 mV resolution and does not require an exact
zero or a unique crossing.
[Complete pair and common ranges](../../../../successors/warwick-cutoff-map-v1/results/study.json)

## Evidence

The forecast multiplies each target cell's warm energy by its donor's
cold-to-warm energy ratio. Each observed energy integrates terminal power
until the first crossing of the applicable cutoff. Because this energy is
nonincreasing in cutoff, exact endpoint energies bound every threshold in
each closed bin. Shared offsets translate all four thresholds by the same
amount. Independent offsets allow each threshold to move separately.
Extremal repeat choices use only the observed repeats, including the
single warm discharge for cell 796. The successor reproduces all 96 prior
anchor pair records and the independent calculation checks 25,897 energies
and 64,000 classifications. [Frozen protocol](../../../../successors/warwick-cutoff-map-v1/protocol.json) · [Inherited findings](warwick-temperature-rate-findings.md) · [Verification](warwick-cutoff-map-verification.json)

The offset scenarios are deterministic sensitivity bounds, with no measured
offset distribution. The same eight cells contribute to multiple pairings.
The temperature changes are within cell, while the 1C and 2C groups use
different specimens. Calibration correlation, independent cells and batches,
causal rate effects and pack behavior remain open.
