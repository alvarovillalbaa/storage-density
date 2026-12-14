# Charge-alignment tolerance of a fixed Hakadi voltage fit

The [preceding study](hakadi-robust-pulse-findings.md) tested a single
calibration across ±50 mAh. At that width, cell 1 exceeded 25 mV
and cell 2 stayed below it in both pulse windows. This successor
finds where the first cell crosses the same descriptive error
threshold as the admitted shift interval grows.

At **zero shift**, the best maximum error on cell 1 is **25.332 mV**
in both windows. The fitted-gain arms also select zero gain there.
Every interval centred on zero contains that excluded case.

Anchoring the interval at **−50 mAh** admits a finite range for
cell 1. The table gives the last attained upper shift and the first
excluded upper shift. These are exact dyadic search endpoints.

| Pulse contribution | Attained upper shift (mAh) | Excluded upper shift (mAh) | Attained error (mV) | Exclusion lower bound (mV) |
|---|---:|---:|---:|---:|
| Zero gain | −31.640625 | −31.591796875 | 24.998972 | 25.001408 |
| Fitted early gain | −31.640625 | −31.591796875 | 24.998972 | 25.001408 |
| Fitted end gain | −30.6640625 | −30.615234375 | 24.998927 | 25.001416 |

The pulse-end fit uses gain approximately 0.254 at the attained
endpoint. Its attained interval can be expressed as a midpoint
of approximately −40.332 mAh with a halfwidth of 9.668 mAh.
That fit increases the maximum admissible interval width by
between 0.9277 and 1.0254 mAh, with endpoints rounded outward.
The early window remains in the same 0.049 mAh bracket as zero gain.
Cell 2 retains its inherited certificate across the full −50 to
+50 mAh range at 10.971 mV with zero gain and 7.035 and 7.087 mV
with early and terminal gain, respectively.

The two interval families start at zero and at the tested −50 mAh
edge, respectively. All trials use the 0.15–1.20 Ah nominal-charge
range. Each trial uses one affine background in nominal charge and
either zero pulse gain or one fitted nonnegative gain. The two
static discharge traces share the same shift. The pulse resistance
keeps its nominal-charge coordinate.

The certificates check every continuous segment of the interpolated
traces, including interior stationary points on the sloped interval
boundaries. Each left-anchored bracket closes to less than 0.05 mAh.
The signed contrasts and attained fits use the same archived cells.
Measured alignment uncertainty and transfer to new specimens remain open.

The independent source audit verified all 42 search probes, checking
2,918,335 quadratic pieces and 323,549 fixed-charge vertices. The
network-denied Gitless export replayed the capture byte for byte.
All 28 unit tests and the replay of 824 base pilot and main
attempts passed.

[Frozen protocol](../../../../successors/hakadi-alignment-budget-v1/README.md) ·
[Exact search records](../../../../successors/hakadi-alignment-budget-v1/results/study.json) ·
[Verification](hakadi-alignment-budget-verification.json)

## Reproduce the verification

```sh
python3.12 -B tools/verify_hakadi_budget_export.py \
  --freeze-sha256 9922e1087921a51b0aa67979e2fc3e6472bf10b230350c3d04743f758b488810 \
  --study-sha256 4e6102eb7bc44550c25d9111cf5ee95098daac560b3d0dfe595429798c41f2ec \
  --replay-python python3 --audit-python python3.12
```
