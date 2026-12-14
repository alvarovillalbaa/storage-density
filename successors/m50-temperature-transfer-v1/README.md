# Transfer of a temperature correction across LG M50 cells

Estimate one temperature coefficient on two complete specimens and
interpolate the third specimen's voltage at 2.5 and 5 A from its
0.5 and 7.5 A anchor curves. Rotate through all three Chen specimens.
Use the inherited common support through the first recorded 3.0 V
contact of each trace. Score both first- and last-sample charge
coordinates and both surface and surface-minus-chamber temperature.
[Published measurements](https://zenodo.org/records/4032561)

For a query current, take the affine interpolation weights of the
two anchor currents. The prediction is the weighted anchor voltage
plus beta times query temperature minus weighted anchor temperature.
Fit beta by minimizing the worst absolute voltage error of the two
training cells across both queries, within ±5 mV/K. Choose the
smallest absolute beta in a tie. Score the held-out curve at this
fixed coefficient, at zero, and at the descriptive best bounded
coefficient for that cell. The primary comparison requires lower
peak error on all three held-out cells under first-sample alignment
with measured surface temperature. Evaluate a 10 mV diagnostic
target separately from the improvement criterion.

At each matched charge the signed error is measured voltage minus
predicted voltage. Piecewise linear interpolation makes its exact
maximum absolute value occur at a knot. Integrate the same signed
error along discharge order for terminal error in Wh on common
support. The peak absolute cumulative work error can occur between
knots when the voltage error crosses zero.

The three cells were exposed in earlier work. Holdout here excludes
the query voltages of that cell from coefficient selection. Its
anchor curves and measured query temperatures are available. The
measured cutoff and end coordinates define the scoring window.
This estimates conditional interpolation across current at fixed
campaign order. Prospective prediction, independent batches, state
of charge, temperature causality, and pack validation remain open.

Run `python3.12 -B run_transfer.py seal`, then `capture --freeze-sha256 PIN`
once. For verification run `replay --freeze-sha256 PIN --study-sha256 HASH`
and `python3.12 -B audit_transfer.py --freeze-sha256 PIN --study-sha256 HASH`.
