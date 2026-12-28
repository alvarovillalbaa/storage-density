# Pulse gain after removing a linear voltage trend

Allowing a free voltage offset and linear trend in extracted charge
brings the best 1C–2C fit below 25 mV in both Hakadi cells at zero
pulse gain. The measured pulse contribution still improves cell 2
by at least **2.485 mV** at the early window and **2.928 mV** at
pulse end. In cell 1, any improvement is at most 0.258 mV and the
enclosures leave a zero improvement possible. The comparison uses
eight anchors from 0.15 to 1.20 Ah and continuous shared charge
translation within ±50 mAh.
[Published measurements](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[Method](../../../../successors/hakadi-affine-pulse-v1/README.md)

| Cell | Pulse window | Zero gain (mV) | Unit gain (mV) | Best nonnegative gain (mV) |
| --- | --- | ---: | ---: | ---: |
| 1 | About one second | 13.837–14.054 | 17.725–17.937 | 13.804–14.050 |
| 1 | Pulse end | 13.837–14.054 | 16.666–16.894 | 13.795–14.042 |
| 2 | About one second | 4.967–5.161 | 4.385–4.635 | 2.181–2.483 |
| 2 | Pulse end | 4.967–5.161 | 7.803–8.037 | 1.788–2.039 |

Endpoints enclose the smallest possible maximum error and round
outward. The zero-gain baseline is shared between pulse windows.
Unit gain helps cell 2 in the early window and worsens the other
three fits. In cell 2, the free-gain witnesses use gains of about
0.487 early and 0.415 at pulse end. The corresponding charge shifts
are +41.162 and +49.487 mAh. These witnesses attain the reported
upper bounds. [Exact certificates](../../../../successors/hakadi-affine-pulse-v1/results/study.json)

The earlier constant-offset analysis excluded every positive gain
at a fixed shift in both cells. With a linear trend admitted, that
exclusion no longer extends to cell 2. Both cells now meet the
25 mV descriptive target with zero gain, so crossing that target
does not identify the pulse contribution.
[Constant-offset comparison](hakadi-pulse-gain-findings.md)

Nine of ten unique fits reach the registered 0.25 mV enclosure
width. Cell 2's early free-gain fit exhausts its 256-split budget
at about 0.300 mV. Its strict improvement remains certified.
This analysis reuses two specimens and fits the trend and gain
on the comparison anchors. Independent charge calibration,
voltage recovery, transfer to other specimens and pack behavior
remain open.

The independent audit rebuilt 497,581 pulse rows, 106,363
static discharge samples and 57,032 difference-grid knots.
It verified all 1,269 shift intervals and 80 witness residuals.
An isolated Gitless export replayed the capture byte for byte
in Python 3.11 and passed the independent audit in Python 3.12.
[Verification](hakadi-affine-pulse-verification.json)

## Replay from the owner repository

```sh
study=successors/hakadi-affine-pulse-v1
freeze=77c34754d171512811ee105e470374da0a2a3fe3c691361218332725acf353b9
capture=bc2fa20bb3c85c8416f911aafeb06b303e831876fcfd3d245a7b1c319db6bc09
python3.11 -B "$study/run_affine.py" replay --freeze-sha256 "$freeze" --study-sha256 "$capture"
python3.12 -B "$study/run_affine.py" audit --freeze-sha256 "$freeze" --study-sha256 "$capture"
python3.12 -B tools/verify_hakadi_affine_export.py --freeze-sha256 "$freeze" --study-sha256 "$capture" \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
```
