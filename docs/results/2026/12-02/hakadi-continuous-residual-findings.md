# Eight charge anchors miss the worst voltage errors in the Hakadi fits

On cell 1, every frozen witness stayed below 14.562 mV at the eight
original charge anchors. Across the complete 0.15–1.20 Ah interval,
the worst errors rose to **37.948–39.225 mV**, above the earlier
descriptive threshold of 25 mV. The largest errors occur near
**0.227–0.230 Ah**, between the 0.15 and 0.30 Ah anchors.
Cell 2 remained below 7.785 mV throughout the interval in all arms.
[Frozen results](../../../../successors/hakadi-continuous-residual-v1/results/study.json)

The study keeps each archived shift, gain, offset and slope. The
two separate-gain and common-gain fits per cell cover the early
and pulse-end windows. The zero-gain witness is the affine-only
control. The archive provides both discharge traces and the pulse
resistance interpolant. These results evaluate the interpolated
residual over the whole modeled charge interval.
[Method](../../../../successors/hakadi-continuous-residual-v1/README.md) ·
[Sparse-fit predecessor](hakadi-common-gain-refinement-findings.md)

| Cell | Frozen witness | Maximum at anchors, mV | Continuous maximum, mV | Charge at maximum, Ah | Signed work error, mWh |
|---|---|---:|---:|---:|---:|
| 1 | Zero gain | 14.053 | 38.937 | 0.2295 | +4.149 |
| 1 | Early, separate gain | 13.965 | 39.225 | 0.2287 | +4.135 |
| 1 | Early, common gain | 14.562 | 38.009 | 0.2300 | +5.037 |
| 1 | Pulse end, separate gain | 13.948 | 39.198 | 0.2287 | +4.140 |
| 1 | Pulse end, common gain | 14.280 | 37.948 | 0.2275 | +4.857 |
| 2 | Zero gain | 5.160 | 6.720 | 0.3089 | +0.057 |
| 2 | Early, separate gain | 2.469 | 7.724 | 0.9595 | −0.059 |
| 2 | Early, common gain | 3.063 | 6.440 | 1.0026 | +0.080 |
| 2 | Pulse end, separate gain | 2.035 | 7.785 | 0.9511 | −0.213 |
| 2 | Pulse end, common gain | 2.368 | 7.317 | 0.9754 | −0.200 |

All ten maxima occur between the original anchors. The common-gain
witness has a smaller continuous maximum than the separate-gain
witness in each cell and pulse window, even though its maximum on
the fit anchors is larger. The comparison ranks the archived
witnesses against continuous support. Finding the best continuous
fit would require a new optimization.

The signed work errors integrate observed minus modeled 1C–2C
voltage difference over matched nominal charge. All five cell 1
witnesses underestimate that work difference by about 4–5 mWh
under their fitted alignments. Each cell 2 error has magnitude below
0.213 mWh. The exact rounded enclosures have widths below
0.000038 mWh. This diagnostic covers the common charge interval
under the fitted alignment. Deliverable work at each trace's own
cutoff and independent specimen transfer remain separate questions.

The independent calculation reconstructs the original 80
anchor residuals and checks 374,201 quadratic pieces across
70 charge gaps. All extrema in the archive occur at a piece
boundary. The analytic test covers a quadratic whose extremum
lies strictly inside a piece. The verification uses the archived
traces and does not add specimens or calibrate charge alignment.
[Verification](hakadi-continuous-residual-verification.json)

## Reproduce the verification

```sh
freeze=b61ae4ab8a3c184a76ca4714fe6ad59b0c26f4373870e38d586cbbccc2c1d797
study=18595fbae603cbe85e86496841f287510bb31d3efc8d73e2493b3681cdd5ca18
python3.12 -B tools/verify_hakadi_continuous_export.py --freeze-sha256 "$freeze" --study-sha256 "$study" \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
```
