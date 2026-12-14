# Charge alignment changes the zero-gain threshold for Hakadi cell 1

Over the full ±50 mAh alignment range, cell 1 can reach **28.394 mV**
maximum error even after refitting the affine voltage background.
One affine model in nominal charge that must cover the entire
shift range needs **30.836 mV**. Cell 2 stays below the descriptive
25 mV threshold under both comparisons. All fits use zero pulse
gain and the interpolated 1C–2C voltage differences.
[Frozen results](../../../../successors/hakadi-zero-gain-alignment-v1/results/study.json)

| Cell | Best refit over shifts, mV | Worst refit over shifts, mV | One affine fit for all nominal shifts, mV |
|---|---:|---:|---:|
| 1 | 24.083 | 28.394 | 30.836 |
| 2 | 6.203 | 10.605 | 10.971 |

Each entry is an exact optimum rounded for display. In both cells
the common absolute-charge intersection gives an attained lower
bound on the best refit. The union gives an attained upper bound
on the worst refit because the active contrast fits inside one
admissible window. Both global brackets therefore close with
no shift subdivision. The independent audit verified 16 affine
certificates against 694,758 source vertices.
[Frozen method](../../../../successors/hakadi-zero-gain-alignment-v1/README.md)

## Exact cell 1 crossing

The post-capture diagnostic first located the cell 1 crossing
between −6.601715 and −6.600952 mAh. Both bracket endpoints use
the same first two absolute-charge contrast points, near 0.206
and 0.429 Ah. The upper endpoint of the fitting window moves
within one linear voltage segment, allowing the crossing to be
solved as a rational number.

Cell 1 meets 25 mV after refitting at every shift from −50 mAh
through **approximately −6.601503 mAh**, including the exact
crossing. At every larger shift through +50 mAh it exceeds 25 mV.
A single absolute-charge affine fit certifies the whole accepted
union. Above the crossing the signed chord exceeds 25 mV, and
the chord at the original upper bracket remains admissible for
all larger shifts.

The crossing concerns translations of the two source traces by
the same amount within a cell. It uses their linear interpolation
and leaves physical charge calibration and independent specimen
transfer open. The 25 mV threshold is a descriptive comparison
inherited from the fixed-shift study.
[Verification and exact crossing](hakadi-zero-gain-alignment-verification.json) ·
[Fixed-shift predecessor](hakadi-continuous-refit-findings.md)

## Reproduce the verification

```sh
freeze=e6b1a0397458266e8ca1a0069ca7f46910153998ca26f53bbea118095e22d458
study=3522a5d72a64bba2b89ae2a9f2dc1b9d700fde45b412fd9e82be922f6583251c
python3.12 -B tools/verify_hakadi_zero_gain_alignment.py --freeze-sha256 "$freeze" --study-sha256 "$study" \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
python3.12 -B tools/check_hakadi_zero_gain_threshold.py --study-sha256 "$study" --prove-crossing
```
