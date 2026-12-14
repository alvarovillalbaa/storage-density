# Persistence and the Hakadi first-contact work jumps

The two original work jumps occur at nominal cutoffs of **3.7113 V**
at 1C and **3.5098 V** at 2C. In all four archived traces, the
first contact with the upper effective threshold occurs at a
single point. Voltage rises above that threshold on both sides
of the contact in the reconstructed trace. Any positive
persistence requirement therefore removes that initial trigger.
The analysis keeps the original thresholds, up to 50 mAh of
advance for either cell, and ±25 mV independent cutoff offsets.
[Original cutoffs](hakadi-continuous-cutoff-findings.md) ·
[Persistence study](../../../../successors/hakadi-cutoff-persistence-v1/README.md)

The table gives worst-case series work under the original
conversion and fixed derating factors. For both rates the right
limit at zero persistence exceeds the 54.743999933 Wh TalTech
stock reference. Monotonicity then keeps the computed energy
above the reference at every positive persistence through the
tested equivalent 2 s. The infimum of the persistence needed
for this energy comparison is zero and is unattained.

| Rate | Zero persistence (Wh) | Right limit as persistence tends to zero (Wh) | 100 ms equivalent (Wh) |
|---|---:|---:|---:|
| 1C | 54.565696 | 54.784744 | 54.813745 |
| 2C | 54.704071 | 54.755062 | 54.784015 |

## Which voltage-side jumps remain

Compare work at each critical nominal cutoff with work as the
voltage cutoff approaches it from below, at the same persistence.
The exact interval partition distinguishes isolated durations
from open intervals between them. The voltage-side jumps below
apply to positive persistence. Duration endpoints are rounded
for display, with exact rationals in the captured result.

| Rate | Positive persistence with a work jump (equivalent ms) | Enclosed jump after conversion (Wh) |
|---|---:|---:|
| 1C | The single duration at 148.540031 | 0.066762–0.066772 |
| 2C | The single duration at 132.548919 | 0.110705–0.110734 |
| 2C | From 367.294101 through 2,000, inclusive | 0.106263–0.106337 |

Every other positive duration in the tested range has exactly
the same pair work on both voltage sides. At 2C the second cell's
trigger changes at 274.346812 ms. The first cell still limits
worst-case series work there. At 1C, the first cell's later trigger
change similarly leaves the pair work equal. These distinctions
follow from bounding the winning charge-advance direction over
each full interval, including the endpoint limits.
[Pair study](../../../../successors/hakadi-persistence-pair-v1/README.md) ·
[Captured interval bounds](../../../../successors/hakadi-persistence-pair-v1/results/study.json)

The clock converts shared extracted charge to equivalent time
using the fixed reference current. The archive describes a sampling
interval of about 100 ms. The exact branch boundaries and very short
durations come from interpolation of those records. Real
low-voltage dynamics and protection behavior remain unmeasured.
Persistence also permits voltage below threshold before the stop,
so certifying the corresponding AC discharge power requires a
separate bound.
[Measurement archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

## Verification

Independent segment clipping checked 20 retained record windows
and all 16 point and interval pieces. Simpson quadrature checked
44 work probes and both exact energy crossings at zero dwell.
The pair audit recovered nine equal-work pieces and seven
positive-jump pieces, counting the two zero-duration controls.
Both frozen results replayed byte for byte from staged sources
on Python 3.11 and were audited on Python 3.12. Both stages
rejected an incorrect result hash.
[Persistence verification](hakadi-cutoff-persistence-verification.json) ·
[Pair verification](hakadi-persistence-pair-verification.json)

```sh
python3.12 -B tools/verify_hakadi_persistence_export.py \
  --freeze-sha256 f370c80caf4f6393ca08d7361c6d7141b77717fb6cfdc0b4c424a7364a104697 \
  --study-sha256 6519feb6c7404c899feb4a489cd1b475d4d90c396ea59123afc387694512254f \
  --replay-python python3.11 --audit-python python3.12
python3.12 -B tools/verify_hakadi_persistence_pair_export.py \
  --freeze-sha256 bd3f8b347d28d52b49c34f93662d5883a7fd2958206517654b9bd73e999b7096 \
  --study-sha256 d220c6b9aa98d46188a3a8bb1947a53b930f7f0c165dd6ff9bb3334245fbc56e \
  --replay-python python3.11 --audit-python python3.12
```
