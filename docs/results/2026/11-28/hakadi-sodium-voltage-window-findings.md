# Usable energy versus voltage cutoff for two sodium-ion cells

In four room-temperature Hakadi 18650 sodium-ion discharges, the
3.0 V first-contact cutoff delivered **55.2–59.4%** of the work
observed through 2.0 V on the same trace. At 2.7 V, the retained
fraction was 70.9–73.9%. Cutting at 3.0 V gave 2.289–2.669 Wh,
or 61.0–71.2 Wh/kg using the listed 37.5 g mass. These are two
specimens with one selected run at approximately 1.5 A and one
at approximately 3.0 A per specimen.
[CC0 source logs](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650/tree/a13c42d6191927a813bdb9e4ea525579c1c8a130/Measurement_Data/static_capacity_tests)

| Cell | Nominal rate | Work at 2.0 V (Wh) | Work at 3.0 V (Wh) | Retention at 3.0 V | Sensitivity at 3.0 V |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1C | 4.492 | 2.669 | 59.41% | 58.02–60.82% |
| 2 | 1C | 4.281 | 2.475 | 57.81% | 56.38–59.27% |
| 1 | 2C | 4.216 | 2.399 | 56.90% | 55.37–58.42% |
| 2 | 2C | 4.146 | 2.289 | 55.21% | 53.69–56.71% |

Sensitivity combines independent effective cutoff shifts of ±25 mV and
the neighboring sample intervals. The four traces reached all six
nominal cutoffs. The lower sensitivity threshold at 1.5 V was outside
the selected discharge phase on every trace.

## Higher current and early cutoff

At 3.0 V, moving from 1C to 2C reduces terminal work by **0.270 Wh**
on cell 1 and **0.186 Wh** on cell 2. About 71% and 73%, respectively,
is work beyond the shorter observed charge interval. The remaining
portion comes from lower terminal voltage over the shared charge
interval. The sensitivity bounds retain a strictly positive total
loss in both cells, while the component intervals overlap. The split
is an electrical accounting identity in extracted charge.

## Common cutoff for a work-retention requirement

The follow-up encloses the highest common cutoff satisfying each
retention fraction over 2.05–3.2 V. Both guarantees use the lower
retention bound for each trace. Above the final column even the upper
bound falls short on at least one trace. Values are rounded outward.

| Work retained relative to 2.0 V | Highest nominal cutoff (V) | Guaranteed through (V) | Ruled out from (V) |
| ---: | ---: | ---: | ---: |
| 80% | 2.572286–2.572305 | 2.545597 | 2.599012 |
| 90% | 2.460789–2.460808 | 2.430695 | 2.490305 |

The follow-up targets were selected after reviewing the discrete cuts.
The result applies to the recorded terminal curves and the stated
sensitivity model. Actual specimen mass, instrument calibration, a
controlled cold comparison and pack-level behavior remain open.
The published archive of NFM discharges at −15 and 25 °C is a separate
candidate for cold analysis. [Cold cycling archive](https://data.mendeley.com/datasets/4mztcdc4gt/1)

[Protocol](../../../../successors/hakadi-sodium-voltage-window-v1/README.md) ·
[First capture](../../../../successors/hakadi-sodium-voltage-window-v1/results/study.json) ·
[Retention boundary proof](../../../../successors/hakadi-sodium-voltage-window-v1/retention-floor/result.json) ·
[Verification receipt](hakadi-sodium-voltage-window-verification.json)
