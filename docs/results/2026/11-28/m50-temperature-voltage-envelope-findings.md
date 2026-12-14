# A temperature term closes part of the LG M50 voltage gap

Across three LG M50 cells at four discharge currents, one shared
temperature coefficient brings the worst voltage residual from
**14.147 mV to 8.352 mV** when charge is aligned from the first
sample and limited to the common portion before 3.0 V. Using
cell-minus-chamber temperature instead gives **8.257 mV**.
Both optima reach the upper end of the diagnostic ±5 mV/K box.
[Chen et al. experimental data](https://zenodo.org/records/4032561)

| Charge alignment | Window | Without temperature (mV) | Cell temperature, ±5 mV/K (mV) | Cell minus chamber, ±5 mV/K (mV) | Cell temperature, free coefficient (mV) | Cell minus chamber, free coefficient (mV) |
|---|---|---:|---:|---:|---:|---:|
| First sample | Full | 115.116 | 111.608 | 111.840 | 78.381 | 78.188 |
| First sample | Before 3.0 V | 14.147 | 8.352 | 8.257 | 7.816 | 7.853 |
| Last sample | Full | 23.834 | 23.679 | 23.779 | 23.401 | 23.670 |
| Last sample | Before 3.0 V | 23.834 | 23.679 | 23.779 | 23.393 | 23.669 |

The model allows each cell its own voltage intercept and nonnegative
effective resistance at every charge depth. The table shows the
smallest uniform residual across all cells and depths with a single
coefficient for the indicated temperature channel. In the 3.0 V
first-sample window, letting the coefficient vary by cell has little
effect at the ±5 mV/K allowance. At last-sample alignment, the
strongest individual correction still needs **11.891 mV or more**
on each cell's pre-contact window. Cell 03 sets the shared residual
in that comparison. The free-coefficient fits of the full first-sample
window still require more than 78 mV with a shared coefficient.
[Exact per-cell fits and coordinate bounds](../../../../successors/m50-temperature-voltage-envelope-v1.0.1/results/study.json)

The first capture stopped at an inherited support check. Its end
grid reused the last curve's extracted charge total. The correction
preserves each total and retains the first failure and frozen
protocol. The corrected full-window results reproduce the original
current-only bounds exactly when the temperature coefficient is zero.
[First failure](../../../../successors/m50-temperature-voltage-envelope-v1/results/capture-failure.json) ·
[Corrected method](../../../../successors/m50-temperature-voltage-envelope-v1.0.1/README.md)

The independent audit reread both temperature channels in all 12
traces, checked 5,450 recorded intervals and verified 64 optimized
fits over 19,684 charge knots across the two support definitions.
An isolated replay reproduced the corrected result byte for byte.
[Independent audit](../../../../successors/m50-temperature-voltage-envelope-v1.0.1/results/audit.json)

The runs use a fixed sequence of currents. The temperature term can
also absorb test history and charge-alignment effects. The comparison
quantifies compatibility with a restricted terminal-voltage model.
Independent temperature and current perturbations at matched
physical state of charge are needed to estimate thermal sensitivity.
[Verification](m50-temperature-voltage-envelope-verification.json)
