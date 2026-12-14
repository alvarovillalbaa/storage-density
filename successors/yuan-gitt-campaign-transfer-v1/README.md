# Voltage differences between the two GITT rest campaigns

The [first study](../yuan-gitt-rest-delay-v1/README.md) compared each
recorded three-hour rest with its own earlier voltages. This successor
uses the five separate 30-minute runs alongside the five long runs.
Pairs match the numeric channel label and cell-type filename suffix.
Specimen identity, initial SOC, thermal history and the voltage error
model remain unknown. The publisher archive is reused without extracting
the CSVs to disk. [Yuan and Stein data](https://zenodo.org/records/17201475)

Compare charge and discharge separately on positive cumulative recorded
pulse-end capacity in mAh, starting from zero for each polarity in each
run. Preserve all 20 pulses per polarity, including those truncated
before the nominal hour. At a measured short-run charge knot inside the
long-run hull, interpolate the long-run 30-minute and three-hour voltages
linearly between adjacent observed knots. Report the signed cross-run
30-minute difference and the signed long-run 30-minute to three-hour
difference at that coordinate. Their sum is the short-run discrepancy
from the interpolated long-run three-hour value. The interpolation and
capacity origin define the comparison.

For offset sensitivity, admit a single translation for the entire
short voltage curve of each matched type and polarity. The translation
halfwidth equals the smaller measured first-pulse charge of the two
runs. Hold the short knot cohort fixed to the knots supported at every
translation. Minimize the largest absolute cross-run 30-minute
difference on that cohort. The objective is a maximum of affine
functions between successive knot crossings. Solve each interval with
rational arithmetic and retain the exact minimum and an attaining
translation. An independent check intersects the strict inequalities
that would be necessary to beat the result on each interval. The
comparison also retains the unshifted error on the same cohort.

The comparison measures differences between logged campaigns at equal
relative throughput under the stated interpolation and shift family.
A rest-protocol effect would require controlled specimen identity,
starting state and ordering. The 10 mV band is a descriptive threshold.
Prior format review inspected headers, membership, current and capacity
fields and pulse/rest clocks. It did not compare the campaign voltages.
