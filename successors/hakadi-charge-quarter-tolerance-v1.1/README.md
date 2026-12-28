# Minimum quarter-current tolerances at the power-only counts

The [100 µA study](../hakadi-charge-quarter-tolerance-v1/README.md)
excludes all three counts below the inherited attaining counts.
This exploratory successor finds how much tolerance admits
those three configurations. It keeps the same traces, voltage
caps, power requirement and four-quarter difference.

The first two search bounds come from the independent power
witnesses. The third uses the centers of the previously
verified equal-total-current support intervals. Their power,
voltage eligibility and quarter differences are recomputed
at the rational starts. The predecessor's interval solver
then encloses the smallest possible difference, with 1 µA
as the target bracket width.

The three cases reuse the same archive. The thresholds
describe that interpolation and power screen. Calibrated
measurement error and synchronized pack operation remain
separate questions.
