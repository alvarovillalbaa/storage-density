# Cell temperature transfer across NASA discharge conditions

The study uses four 24°C pulsed-current cells and four 4°C
constant-current cells. For each target it compares calibration on
other cells of the same condition with calibration on the opposite
condition. The archived source histories were exposed in earlier
voltage studies. [Protocol](protocol.json) ·
[NASA dataset](https://catalog.data.gov/dataset/li-ion-battery-aging-datasets)

A nonnegative current-squared term acts as a heating proxy. The
finite-time-constant model also exchanges heat relative to the
reported ambient. The first recorded temperature anchors each
rollout and subsequent temperatures supply the evaluation targets.
The no-loss and persistence baselines use the same anchor.

An independent scalar reader and Decimal recurrence check the
fitted coefficients and forecast metrics. They share the bounded
MAT container parser and the source bytes.

```sh
python3 -B run.py replay --freeze-sha256 "$(shasum -a 256 freeze.json | cut -d ' ' -f 1)"
```
