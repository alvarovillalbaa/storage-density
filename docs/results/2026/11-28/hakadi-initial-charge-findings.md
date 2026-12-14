# Initial-charge alignment changes the Hakadi cutoff comparison

Across all nominal cutoffs from 2.05 to 3.2 V, both Hakadi specimens
retain a positive 1C–2C terminal work gap for initial-charge
alignment differences through **34.392 mAh** with a shared ±25 mV
cutoff shift. Independent cutoff shifts reduce the common allowance
to **9.536 mAh**. Both bounds are for the same four test traces and
adjacent-sample cutoff brackets.
[Source experiments](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650) ·
[Earlier unshifted cutoff study](hakadi-sodium-coupled-cutoff-findings.md)

| Cutoff shift | Specimen | Last certified allowance (mAh) | First failing witness on the 1 µAh grid (mAh) | Nominal cutoff of witness (V) |
| --- | ---: | ---: | ---: | ---: |
| Shared | 1 | 66.019 | 66.020 | 2.6597 |
| Shared | 2 | 34.392 | 34.393 | 2.0500 |
| Independent | 1 | 20.473 | 20.474 | 2.5934 |
| Independent | 2 | 9.536 | 9.537 | 2.6068 |

The final column identifies a nominal voltage that attains the
minimum for the given specimen and model. Other effective cutoffs
can share it. The exact transition in allowance lies between the
last guaranteed point and the first failing point. Each failure
witness discards the stated prefix from the slow trace and uses
admissible opposing sample-stop endpoints. The shared witness for
specimen 2 uses a common cutoff of 2.0261 V. The independent witness
uses 2.6318 V on 1C and 2.5818 V on 2C.
[Uniform guarantees and attained cutoffs](../../../../successors/hakadi-initial-charge-v1.1/results/study.json)

At a nominal 3.0 V, a smaller initial-charge shift can change
which contribution dominates. The table gives the last guaranteed
allowance and the first failing allowance on the 1 µAh grid.

| Guarantee at 3.0 V | Specimen 1 (mAh) | Specimen 2 (mAh) |
| --- | ---: | ---: |
| Charge-reach contribution dominates, shared shift | 52.412–52.413 | 39.533–39.534 |
| Positive total work gap, shared shift | 68.061–68.062 | 46.910–46.911 |
| Positive total work gap, independent shifts | 39.694–39.695 | 18.879–18.880 |

Independent cutoff shifts already admit either contribution ordering
at 3.0 V with zero initial-charge displacement. Under a shared
cutoff shift and a 25 mAh alignment allowance, both specimens retain
positive total loss over the full domain. The common charge-reach
dominance band begins at 2.4871 V, compared with 2.4297 V with
zero displacement. The exact archive keeps the work-gap and
dominance tests for five allowances and all five checkpoint voltages.
[Alignment sweeps and witnesses](../../../../successors/hakadi-initial-charge-v1/results/study.json)

The audits reintegrated 106,363 voltage/current samples using
independent Simpson quadrature and bounded the inverse charge with
an integer square root. They checked 345,000 interval roles and
40 checkpoint limits, plus 47,004 cutoff roles for the four uniform
limits. Both studies replay byte for byte without network access.
The results test an authored alignment on observed terminal curves.
Actual initial state, instrument calibration, cold discharge and
transfer to installed packs remain open.
[Verification](hakadi-initial-charge-verification.json)

## Reproduce from the owner repository

```sh
python3.12 -B tools/verify_hakadi_alignment_export.py \
  --replay-python "$(command -v python3.11)" \
  --freeze-sha256 8d9d0865433210c389fcc673efb980ad0ac0ab3ecc8dbe73fa1df35714d29725 \
  --study-sha256 26d1b6ed46ae49879748dad43e31487024c46ac3445b8317176b4efcfb320b6c \
  --uniform-freeze-sha256 21db207905e3a4c7a47bfa27ee0bc6b4cb5289b34d6a459cf0b757ab87c182ec \
  --uniform-study-sha256 a24088152df99e98f04c3d70deab5a6e2727c4fea75d912bafd0c565228992c0
```
