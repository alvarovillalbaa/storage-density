# Monotone incremental-charge voltage proxy

This additive exploratory study asks whether a fixed monotone piecewise-linear
charge trend improves the exposed NASA voltage benchmark compared with its
frozen quadratic trend. Fit only B0025. Score all four complete cell histories
without new model selection, refitting, sample trimming or Capacity/SOC features.
All source histories and prior outcomes were already exposed. This is neither
a new holdout nor physical OCV, SOC, resistance or chemistry identification.

Two new arms use Rint and the parent's selected 100 s one-RC dynamics. Both use
eight nonnegative charge-drop slopes at fixed 0.25 Ah intervals through 1.75 Ah,
with an unbounded final tail. The same measured initial voltage anchors every
discharge. Nonnegative resistance coefficients retain the parent current-drop
convention. See the [derivation](reference.md), [protocol](protocol.json) and
[deviation](deviation.json). The parent negative result remains immutable.

The numerical fitter enumerates all NNLS faces within at most ten columns.
A separate Decimal80 feature/fit implementation audits coefficients and loss
before scoring, then checks predictions and metrics. KKT and numerical agreement
are not evidence of physical model accuracy or statistical parameter certainty.
Trend knots, RC constant, limits and tolerances are fixed before new fits.

Commands use Python 3.11/3.12 standard library, without installation:

```sh
python3.12 -B -m unittest discover -s successors/monotone-charge-v1/tests/unit
python3.12 -B successors/monotone-charge-v1/study.py seal
python3.12 -B successors/monotone-charge-v1/study.py fit --freeze-sha256 FREEZE
python3.12 -B successors/monotone-charge-v1/study.py fit-audit --freeze-sha256 FREEZE --fit-sha256 FIT
python3.12 -B successors/monotone-charge-v1/study.py evaluate --freeze-sha256 FREEZE --fit-sha256 FIT --fit-audit-sha256 FIT_AUDIT
python3.12 -B successors/monotone-charge-v1/study.py evaluation-audit --freeze-sha256 FREEZE --fit-sha256 FIT --fit-audit-sha256 FIT_AUDIT --evaluation-sha256 EVALUATION
```

Append `-replay` to each scientific action and supply its externally recorded
output hash (`--fit-sha256`, `--fit-audit-sha256`, `--evaluation-sha256` or
`--evaluation-audit-sha256`). Captures are exclusive; failures remain retained.
Only required source members are read from the existing pinned archive.
No data download, redistribution, provider, physical operation, installation,
publication or original optimizer change is authorized by these commands.
