# A surface threshold trades off missed core warming and cool alarms

Across three instrumented LG M50 cells in Warwick's Figure 17,
**252** of **2,392** jointly legible columns put the core strictly
above 31 °C after expanding both channels by ±0.25 K. Another
1,754 put it strictly below. The remaining 386 touch or straddle
the reference. The counts are columns in displayed curves across
42 cell-cycle windows. [Published experiment, Figure 17](https://wrap.warwick.ac.uk/id/eprint/167265/)

| Common surface threshold | Guaranteed alarms among 252 hot columns | Possible alarms among 1,754 cool columns |
| --- | ---: | ---: |
| 31 °C | 8 | 0 |
| Just above 28.791667 °C, the boundary for guaranteed cool silence | 184 | 0 |
| 26.952797 °C, the highest threshold guaranteeing all hot alarms | 252 | 89 |

The table displays rounded numbers. The exact cool-silence step
is `(691/24, 1269/44]` °C and complete hot detection requires a
threshold at or below `15417/572` °C. The boundaries are about
1.839 K apart. At 31 °C, the surface is definitely below the
alarm point on 12 hot columns and its alarm status is unresolved
on 232. With the lower threshold that guarantees full detection,
all 89 cool alarms are possible within their reading bounds
and zero are forced.
[Exact counts and interval endpoints](../../../../successors/warwick-core-surface-v1/surface-alarm-v1/results/study.json)

Giving each cell its own threshold reduces the possible cool
alarms for complete hot detection from 89 to 34. All three
cells still have overlapping constraints under the added
reading error. Using the figure bounds alone at 31 °C,
cell 1 admits complete separation on `(665/24, 3995/143]`
°C. The combined panels still lack a threshold with both
guarantees.

The complete profile also admits thresholds with zero definitely
wrong columns in every comparison. The result establishes
a trade-off between guarantees under the declared uncertainty.
The raw paired readings, the timing of actual alarms, and
transfer to discharge or pack conditions remain unverified.
[Registered method](../../../../successors/warwick-core-surface-v1/surface-alarm-v1/README.md) ·
[Verification](warwick-surface-alarm-verification.json)
