# One Hakadi pulse calibration over the charge alignment range

Over ±50 mAh of charge alignment, one affine background and one
nonnegative pulse gain per cell and window need **30.836 mV early
and 30.817 mV at pulse end** on cell 1. Its early optimum uses
zero gain. The terminal pulse reduces the error by only 0.019 mV.
Cell 2's maximum errors fall by **3.936 and 3.885 mV** to 7.035
and 7.087 mV. Only cell 2 meets the descriptive 25 mV threshold
across the admitted shifts with one calibration.
[Frozen fits and exact certificates](../../../../successors/hakadi-robust-pulse-v1/results/study.json)

The analysis reuses the 1C and 2C discharges, the recorded early
and terminal pulse resistances and the continuous 0.15–1.20 Ah
nominal-charge interval. At each nominal charge, both static
traces share a single translation within that cell. The affine
background and pulse resistance use nominal charge. The
observed voltage difference and current difference use absolute
charge after translation.
[Protocol](../../../../successors/hakadi-robust-pulse-v1/protocol.json) ·
[Zero-gain predecessor](hakadi-zero-gain-alignment-findings.md)

| Cell | Pulse window | Fixed zero-gain error, mV | Fixed fitted-gain error, mV | Fixed gain | Refit at +50 mAh, mV | Worst refit across shifts, mV |
|---|---|---:|---:|---:|---:|---:|
| 1 | Early | 30.836 | 30.836 | 0 | 28.270 | 28.270–28.394 |
| 1 | End | 30.836 | 30.817 | 0.046876 | 28.231 | 28.231–28.394 |
| 2 | Early | 10.971 | 7.035 | 0.528250 | 5.925 | 5.925–7.036 |
| 2 | End | 10.971 | 7.087 | 0.360248 | 5.513 | 5.512–7.087 |

Point estimates are rounded. The worst-refit intervals are
rounded outward. Their lower bounds use the largest minimum
among the refits at ±50 mAh and at each cell's inherited
worst zero-gain alignment. The upper bounds use the better of
the robust fitted-gain and inherited per-shift zero-gain bounds.
For cell 1, refitting at −50 mAh reaches 24.083 mV early and
24.013 mV at pulse end. Refitting at +50 mAh still exceeds 25 mV
in both windows.

All sixteen fitted-gain brackets close exactly. The finite
lower certificates cancel the affine background with either a
same-charge contrast or a three-charge chord contrast. The
continuous upper certificates check the piecewise-linear
constant-charge faces and the piecewise-quadratic extreme-shift
faces, including interior stationary points. The archive supports
the comparisons under the registered interpolation. Measured
alignment and new-specimen transfer remain open.
[Method](../../../../successors/hakadi-robust-pulse-v1/README.md) ·
[Verification](hakadi-robust-pulse-verification.json)

## Reproduce the verification

```sh
freeze=9c678e6380ed1eb3b5cc76650771370f63d421defb2074a8c9f8bacde41a3e60
study=882c76a57b607c95155f491be81a99d2a6f9bdbf4628434b634ca55f8a6c3e07
python3.12 -B tools/verify_hakadi_robust_pulse_export.py --freeze-sha256 "$freeze" --study-sha256 "$study" \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
```
