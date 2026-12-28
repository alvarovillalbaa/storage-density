# Fewer voltage readings during GITT rests

At two hours, **13 evenly spaced readings** preserve all 193
three-hour forecasts that met the ±10 mV midpoint criterion
with one-second sampling. The same schedule hides all six
prefix incompatibilities that the full clock detected at ±1 mV
with no allowed outliers. Keeping every reading in the first
minute and then sampling every ten minutes takes **73 readings**
and preserves both results. All schedules in the table cover
all 200 held-out readings when up to two prefix readings may
be arbitrary.
[Yuan and Stein archived measurements](https://zenodo.org/records/17201475) ·
[One-second comparison](yuan-gitt-sparse-reading-findings.md)

| Prefix | Sample clock | Readings | Two-discard forecasts at ±10 mV | Zero-discard incompatibilities detected |
|---|---|---:|---:|---:|
| 1 h | Every second | 3,601 | 180 | 6 |
| 1 h | Every 5 s | 721 | 179 | 0 |
| 1 h | First minute plus every 5 s | 769 | 179 | 6 |
| 2 h | Every second | 7,201 | 193 | 6 |
| 2 h | Every 10 min | 13 | 193 | 0 |
| 2 h | First minute plus every 10 min | 73 | 193 | 6 |
| 2 h | Every 15 min | 9 | 190 | 0 |
| 2 h | First minute plus every 15 min | 69 | 190 | 6 |

The 13- and 73-read schedules are the fewest-read designs
within their respective registered families that retain all
193 precise two-hour forecasts. The 15-minute cadence loses
three of those forecasts even with the complete first minute.
The 73-read schedule still widens the worst affected midpoint
halfwidth by 5.868 mV when rounded upward. That rest was
already outside the ±10 mV target with one-second sampling.

At one hour, the finest tested sparse schedule loses one
forecast even with the first-minute window. File 11, step 26
widens from 9.906 to 10.027 mV, using rounded halfwidths.
At every tested sparse cadence and both delays, the regular
clock misses all six dense incompatibilities and the early-window
clock detects all six. This separates the acquisition requirements
for learning the late voltage and detecting early shape violations.

The frozen method preserves physical sample times. It applies
the monotone-concave restriction with ±1 mV at the retained
prefix readings. The three-hour observation enters only after
the forecast bounds are computed. The results are retrospective
for 200 archived rests. Equilibrium voltage, actual instrument
error and transfer to new specimens remain open.

The audit verified 12,800 forecast roles and 972 exhaustive
irregular-clock toy comparisons. Python 3.11 reproduced the
canonical JSON byte for byte after decompression, and the
independent audit ran under Python 3.12. Both ran in a read-only,
network-denied Gitless export. All 25 native unit tests passed.

[Method](../../../../successors/yuan-gitt-sampling-v1/README.md) ·
[First study result](../../../../successors/yuan-gitt-sampling-v1/results/study.json.gz) ·
[Verification](yuan-gitt-sampling-verification.json)

## Reproduce the verification

```sh
python3.12 -B tools/verify_yuan_sampling_export.py \
  --freeze-sha256 efc40e77fb5361893a446d441167631806f8b13a04db4a4c93a214c092020674 \
  --study-sha256 a3bb0312b11902317d6f5633a4a1e7d282337590118a486cacbff5adacc0d \
  --replay-python python3.11 --audit-python python3.12
```
