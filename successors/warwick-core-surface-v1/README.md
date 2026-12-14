# Where a surface threshold misses internal heating in Figure 17

Use the published raster in Gulsoy, Vincent, Sansom and Marco
(2022), Figure 17(a–c), from the [Warwick open-access copy](https://wrap.warwick.ac.uk/id/eprint/167265/).
It plots one core and one surface sensor on each of three
instrumented LG INR21700-M50 cells during the last 20 cycles.
The figure is distributed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The retained derivative is an unrescaled RGB decode of the
embedded image. Input and extraction identities are pinned.

The primary comparison uses **30 °C absolute temperature** for
both channels. This is 5 K above the reported 25 °C chamber
setpoint. It differs from the first-discharge-sample reference
in the Stanford and air-taxi work. Compare the 14 displayed
excursions in each of the three panels after the plot legends
and before the clipped last cycle. Cycles share specimens.

Use published tick positions to calibrate the two axes. At each
column, recognize the line colors in that column and both
neighbors. Take the full vertical range of selected pixels,
widen it by two pixels, and range over both vertical tick
anchor intervals. Require both line colors in all three columns.
Apply both the printed-figure comparison alone and a further
modeled ±0.25 K independent offset on each reading. Record
where the lowest resolved core temperature is above 30 °C and
the highest resolved surface temperature is below 30 °C.
Unresolved or overlapping colors contribute no witness.

Reported durations are spans between visible column centers,
scaled by the largest admissible horizontal axis span. These
are bounds on the displayed trace under the declared extraction
model. The raster does not recover logger timestamps, exact
first contacts, unobserved pixels or raw instrument precision.

A newer [Warwick data release](https://data.mendeley.com/datasets/bf6fksxpp2/2)
offers raw or processed signals. The bounded archive inspection
records one solid compressed stream and its published identity.
Figure 17 comes from the earlier article. The newer archive's
paired raw measurements remain an independent evidence need.

```sh
pdfimages -f 11 -l 11 Gulsoy-2022.pdf figure17
python3.12 -B -m unittest discover -s tests
python3.12 -B run_core.py replay --freeze-sha256 <pin>
python3.12 -B audit_core.py --freeze-sha256 <pin>
```
