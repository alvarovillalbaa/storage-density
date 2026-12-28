# Forecasting late LG M50 rest voltage

Twelve archived rests follow constant-current LG M50 discharges at
0.5, 2.5, 5 and 7.5 A. Each forecast uses six selected samples from
the first ten minutes of one rest and holds out the whole cell from
all donor calibration. The study scores forecasts at 30, 60 and
120 minutes. The 120-minute observation is the primary endpoint.
[Published cycler logs](https://doi.org/10.5281/zenodo.4032561) ·
[Chen et al. 2020, experimental validation](https://doi.org/10.1149/1945-7111/ab9050)

The empirical comparators are persistence and the mean voltage
increment of donor cells, pooled or matched by preceding current.
Two parametric shapes model recovery using an exponential or a
shifted inverse-square-root tail. Each holds the last causal
observation fixed and fits one nonnegative amplitude on the earlier
samples. Each time scale is either fitted on that prefix or selected
by scoring complete rests of the other cells. The latter selection
can use the donor cells' full two-hour recordings. All arms share
the same held-out observations and nominal forecast times.

The 5 mV diagnostic is authored. This study measures forecast error
against finite-time voltage. Voltage relaxation, cell temperature,
depth of discharge and cycling history can all affect the target.

Replay uses the standard library and the adjacent pinned datasets.
Supply the independently recorded hash of `freeze.json`.

```sh
python3.12 -B run.py replay --freeze-sha256 <sha256>
```

[Findings](../../docs/results/2026/11-25/m50-rest-forecast-findings.md) ·
[Verification](../../docs/results/2026/11-25/m50-rest-forecast-verification.json)
