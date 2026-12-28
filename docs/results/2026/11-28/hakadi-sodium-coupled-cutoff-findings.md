# Cutoff calibration changes which contribution dominates the Hakadi work loss

Doubling measured discharge current from about 1.5 to 3.0 A reduces
terminal work in both Hakadi sodium-ion specimens across the entire
2.05–3.2 V interval under the inherited ±25 mV cutoff sensitivity.
With one effective cutoff offset shared between each specimen's two
traces, earlier cutoff contributes more than the matched-charge
voltage drop in **both specimens from 2.4297 through 3.2 V**.
With independent offsets, no cutoff certifies the same dominant
contribution in both specimens.
[Source experiments](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[Earlier discrete comparison](hakadi-sodium-voltage-window-findings.md)

At a nominal 3.0 V, the difference between the charge-reach and
voltage contributions has these bounds. A positive value means
earlier cutoff explains more of the loss. Bounds are rounded outward.

| Specimen | Shared cutoff offset (mWh) | Independent cutoff offsets (mWh) |
|---:|---:|---:|
| 1 | 110.303–121.375 | −0.215–233.168 |
| 2 | 82.149–90.623 | −27.479–200.698 |

Both orderings are attainable at 3.0 V under the independent
offset and adjacent-sample bracket model. The direct coupled
calculation keeps the shared charge in both work contributions.
On all admitted prefixes, twice the lowest terminal voltage exceeds
the highest voltage of the other trace, which fixes the sign of
both derivatives and makes the opposing charge corners extremal.
[Continuous proof and band boundaries](../../../../successors/hakadi-sodium-coupled-cutoff-v1/results/study.json)

The follow-up allows any difference between effective cutoffs while
keeping each within ±25 mV of the nominal cutoff. The two columns
give the infimum of the differential allowance that could remove
strict charge-reach dominance.

| Nominal cutoff | Specimen 1 (mV) | Specimen 2 (mV) |
|---:|---:|---:|
| 2.05 V | 0, attained | 0, attained |
| 2.50 V | 36.5 | 18.4 |
| 2.70 V | 31.9 | 24.9 |
| 3.00 V | 49.6 | 37.3 |
| 3.20 V | Holds across 0–50 mV | 48.2 |

Every positive infimum in the table preserves dominance at
equality. Above it a failing condition is possible. The exact
openness follows from the half-open first-stop intervals in the
published voltage ticks. At 3.0 V the stored witnesses reverse
the order at differences of 49.65 and 37.35 mV, respectively.
[Exact skew limits and witnesses](../../../../successors/hakadi-sodium-cutoff-skew-v1/results/study.json)

The independent audit reintegrated 106,363 electrical samples and
checked 69,000 atomic interval decisions, six top endpoints and ten
skew boundaries. Threshold offsets are sensitivity assumptions on
the effective cutoff. Instrument calibration, initial-state effects,
electrode mechanisms, controlled cold discharge and pack transfer
remain open.
[Verification](hakadi-sodium-coupled-cutoff-verification.json)

## Replay from the owner repository

```sh
python3.11 -B successors/hakadi-sodium-coupled-cutoff-v1/run_cutoff.py replay \
  --freeze-sha256 a76bfcd7683dec886a50e234593401812121dacb9a3daa9791a22fd7c0bbe496 \
  --study-sha256 c33f2b19597eccf057abdfcb0685c3a0af9dea246ea251114953a6aac22a6487
python3.11 -B successors/hakadi-sodium-cutoff-skew-v1/run_skew.py replay \
  --freeze-sha256 5ccc836174c9e641f0ff3808efbcfdafc68a7117650f055ab7c52a18ed7cfb90 \
  --study-sha256 b50d570d31dd63710380b02a4bc1d0afdc1c8f6a49780628c696223b20b9bbfb
```
