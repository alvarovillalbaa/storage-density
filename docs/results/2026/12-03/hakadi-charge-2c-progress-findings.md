# Recharge progress at the post-2C power window

The **83-string** post-2C power witness occurs around
**52.72 minutes into cell 1's recharge and 58.79 minutes
into cell 2's recharge**. By those starts the two cells
have received about **80.3%** and **88.6%**, respectively,
of the nominal ampere-hours recorded in each full recharge
phase. The percentages describe accumulated input from the
first archived recharge sample.
[Hakadi static-test records](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650#static-capacity-tests) ·
[Inherited power and timing witness](hakadi-charge-2c-channel-lag-findings.md)

| Cap per cell (V) | Cell 1 start envelope (min) | Cell 2 start envelope (min) | Minimum excess input charge in cell 2 (mAh) | Nominal pack terminal input before the windows (Wh) |
|---:|---:|---:|---:|---:|
| 4.0400 | 52.60–52.77 | 58.67–58.83 | 132.84 | 676.94–679.28 |
| 4.0760 | 51.22–53.70 | 58.67–60.06 | 128.88 | 675.16–692.80 |

Intervals are rounded outward and positive lower bounds
are rounded down. The projection retained 109 and 943
nominal start-pair boxes at the two caps, using the
full-window voltage limit, static lower-corner power
and worst static quarter-current constraints. Zero start
error and zero channel lag are included in the certified
uncertainty sets, so these outer bounds cover any pair that
qualifies for the full uncertainty case.

Cell 2 has received at least **128.88 mAh more** than
cell 1 in every surviving pair, even allowing both current
bias corners. A two-cell series path carrying the same
current through both cells accumulates equal charge from a
common origin. The archived recharge starts therefore
cannot both represent that origin for a qualifying pair.
Using a common charge coordinate would require separately
establishing the phase offsets. The certified robust pair
supplies an upper bound of **133.75 mAh**, rounded up, on
the smallest achievable mismatch at either tested cap.

The pack values are cumulative nominal terminal **input
work** under the same 83-string scaling, with nominal
channel alignment. Mapping them to present SOC and
AC-deliverable stock requires an identified initial state
and a transfer model for retained energy.
[Exact projections and witness](../../../../successors/hakadi-charge-2c-progress-v1/results/study.json) ·
[Frozen method](../../../../successors/hakadi-charge-2c-progress-v1/README.md) ·
[Replay and audit](hakadi-charge-2c-progress-verification.json) ·
[EN-03 interpretation](../../../../../energy-orchestration/docs/results/2026/12-03/solar-hakadi-charge-2c-progress-sizing.md)
