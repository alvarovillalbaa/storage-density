# Energy to cutoff for LG M50 across two laboratories

Compare the six Stanford LG INR21700-M50 records at a 25 °C chamber
setting and nominal 5 A with three LG M50 cells from Chen et al. at the
same setting and measured current. The Chen files are the three
publisher-matched Maccor logs under CC BY 4.0. Steps 7, 12, 17 and 22
are the four full constant-current discharge stages after charging.
Use mode D, positive logged discharge current, and elapsed step time.
Step 2 is an initial discharge before the full-charge sequence.
[Chen et al., version 1 data](https://doi.org/10.5281/zenodo.4032561) ·
[Article](https://doi.org/10.1149/1945-7111/ab9050) ·
[Stanford data](https://doi.org/10.17632/kxsbr4x3j2.2).

Use the [frozen Stanford arithmetic](../stanford-discharge-energy-v1/README.md)
for both sources. Begin at the first recorded discharge sample, reconstruct
voltage and current as affine, and integrate their product in Wh up to the
first crossing of each diagnostic threshold. Verify the reported values by
independent Simpson integration. Each energy bracket uses cumulative energies
at the samples surrounding the crossing. Keep absent crossings censored.

For each higher cutoff, divide its energy by the same cell's energy to
2.7 V. Bracket retention by the higher-cutoff lower energy divided by the
2.7 V upper energy, and the higher-cutoff upper energy divided by the 2.7 V
lower energy. Cap the upper ratio at 1. The transport comparison derives
each outer reference envelope from all six Stanford cell brackets. Score
each Chen cell against it at matched current. Also compare the absolute
Stanford median Wh with a prediction formed by multiplying its median
ratio by the target cell's observed 2.7 V Wh. That second prediction
assumes a deeper discharge result for the target is already available.

For a sampling sensitivity, keep every 30th row of the matched Stanford
traces, plus the last row, and recompute energies and ratios. The Chen
data have nominal 30-second or finer event logging. Decimation tests
one change in sampling on the same Stanford curves. Use the Chen
0.1C, 0.5C, 1C and 1.5C stages descriptively within each of its cells.

The source paper describes two-hour rests following charge and discharge
in its validation experiments. The Stanford dataset uses one-hour rests.
The Chen logs supply nominal temperature and directly logged temperature
channels, and the matching uses the mean measured discharge current.
Protocol, fixture and lot differences remain confounded. The evidence is
limited to the published samples and their first observed discharge
windows. No separately measured per-cell masses enter the comparison.

```sh
python3.12 -B run.py replay --freeze-sha256 <digest-from-verification>
```
