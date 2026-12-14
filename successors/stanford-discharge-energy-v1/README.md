# Common terminal voltage at matched label rates

This EN-02 protocol asks whether gravimetric delivered energy orders three
commercial cell models differently as the required terminal voltage increases.
It also measures how much each cohort's median energy changes from 2.7 V to
3.2 V. The matched conditions are 1C and 3C at nominal 5 °C and 25 °C,
including all six published cell IDs per model and condition, for 72 runs.
These two rates probe a load contrast within the common published matrix.
The lower and room-temperature chamber settings give a direct cold-to-room
comparison. The 2.7 V threshold connects to the earlier EN-02 NASA metric,
3.0 V provides an interior comparison, and 3.2 V probes the higher-voltage
service requirement. The models from the NASA study are outside this protocol.

## Observations and calculation

Use step 5 of the original Arbin workbook, with elapsed step time in seconds,
terminal voltage in V and negated reported current in A. Begin at the first
step-5 sample. Integrate electrical energy until the first recorded
at-or-below crossing, interpolating voltage and current linearly on each
interval. For a full or clipped interval of length `h`, with endpoint
values `V0,V1,I0,I1`, the exact integral of the reconstructed power is
`h * (2*V0*I0 + V0*I1 + V1*I0 + 2*V1*I1) / 21600` in Wh.
The first at-or-below sample bounds the crossing by itself and its predecessor.
The corresponding cumulative energies bound the interpolation's energy over
that bracket. These bounds cover uncertainty about where to stop within the
chosen sample interval, conditional on the between-sample reconstruction.

A run already at or below the threshold at its first step-5 sample delivers
zero in the observed window. A run that ends above the threshold is recorded
as right-censored with observed energy through its final measurement. It has
no finite upper bound assigned. A gap over 2.1 seconds or mean current more
than 10% away from the label-rate times nominal capacity makes a run
ineligible for ranking while keeping its measurements and derived rows.
Use measured current for all integrations. Tabulate actual currents from the
full discharge window. Divide Wh by each model's published listed mass for
Wh/kg, and also retain Wh and Wh per nominal Ah. Individual masses are unknown.

Report group min, median and max for six comparison-eligible runs, and withhold
the ranking for any condition missing one of those complete groups. For each
condition and cutoff, a pair's separation is classified as robust to observed
cell spread and the stop bracket only if one group's lowest left-end energy
exceeds the other's highest right-end energy. Other pairs are indeterminate
under that rule. The repeated cell IDs across conditions are descriptive
matches. The ranges are sample extrema. Model, model configuration and
cathode chemistry are confounded. Common cutoffs express a comparison
requirement and need not correspond to the same state of charge. The protocol
does not measure pack-level specific energy, extrapolate to other cells or
estimate sampling or instrumentation uncertainty.

## Source and replay

Data are by Edoardo Catenaro and Simona Onori, Stanford Energy Control Lab.
The [version 2 deposit](https://doi.org/10.17632/kxsbr4x3j2.2) is licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [data article](https://doi.org/10.1016/j.dib.2021.106894) documents the
experimental method and original termination limits. This derivative
extracts step-time, voltage, current and skin-temperature values as published
into a compact gzip CSV. The source manifest pins the 72 workbooks and the
authors' specification workbook by URL, byte count and SHA-256. The upstream
workbooks remain available from those URLs. To independently regenerate the
extract, place the pinned files in a directory and run the extraction to a
new path. Compare decompressed bytes if the local gzip implementation differs.

```sh
python3.12 -B study.py extract /path/to/workbooks /tmp/step5.csv.gz
python3.12 -B study.py replay > /tmp/stanford-replay.json
python3.12 -B audit.py /tmp/stanford-replay.json
```
