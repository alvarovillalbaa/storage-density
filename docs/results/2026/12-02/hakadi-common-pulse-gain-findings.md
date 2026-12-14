# Cost of sharing one pulse gain between two Hakadi cells

For these two measured sodium-ion cells, a common gain adds at most
**0.965 mV** to the worst cell's best separate 1C–2C fit with the early
pulse response and at most **0.735 mV** at pulse end. Each specimen
keeps its own affine voltage background and ±50 mAh charge translation.
The common gain is fitted separately for each pulse window.
[Published traces](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[Frozen method](../../../../successors/hakadi-common-pulse-gain-v1/README.md)

| Pulse response | Minimum extra residual over archived feasible fits (mV) | Minimum extra residual over exact separate optima (mV) | Attained common gain | Cell 1 residual (mV) | Cell 2 residual (mV) |
| --- | ---: | ---: | ---: | ---: | ---: |
| About one second | 0–0.664 | 0–0.965 | 0.28926 | 14.713 | 3.146 |
| Pulse end | 0–0.486 | 0–0.735 | 0.24906 | 14.505 | 2.524 |

Interval endpoints round outward. The absolute residuals are maxima over
the eight original charge anchors from 0.15 to 1.20 Ah. The shared-gain
witness shifts are −27.051 and −2.148 mAh early, and −28.711 and +9.570 mAh
at pulse end, for cells 1 and 2 respectively. All four absolute residuals
clear the prior descriptive 25 mV ceiling.
[Exact certificates and residual vectors](../../../../successors/hakadi-common-pulse-gain-v1/results/study.json)

Both searches stopped at 512 splits with widths of about 0.664 and
0.485 mV against the archived feasible fits. These exceed the registered
0.333 mV width. A zero minimum penalty remains possible in both windows.
The upper endpoints use feasible common-gain fits and the certified lower
bounds from the separate fits. They remain valid at the subdivision cap.
[Separate cellwise fits](hakadi-affine-pulse-findings.md)

The result quantifies sensitivity to sharing a fitted coefficient on reused
traces. Both charge alignments and affine backgrounds are fitted on the
same anchors. Predictive performance on another specimen, independently
measured alignment, and a physical interpretation of the gains remain open.
Stanford documents another pair of cells measured at multiple temperatures.
Its source trace files were unavailable to this run.
[Stanford sodium-ion dataset](https://doi.org/10.17632/j44rvwcpff.2)

The independent audit rebuilt pulse ratios and interpolated voltage and
current differences from the source rows. It verified 1,026 rectangles and
32 witness residuals. The isolated Gitless export replayed the capture
byte for byte in Python 3.11 and passed the independent audit in Python 3.12.
Both wrong-hash controls were rejected.
[Verification](hakadi-common-pulse-gain-verification.json)

## Reproduce the verification

```sh
freeze=effa97b717a7d4d9bfdd0d2f87810db829e53382a22151b5dbaa70f6b13d85ff
study=41f76a15bdcbdc7779e91792d6ec0abf410f7b0924f090e60dd93be6b59c80d5
python3.12 -B tools/verify_hakadi_common_export.py --freeze-sha256 "$freeze" --study-sha256 "$study" \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
```
