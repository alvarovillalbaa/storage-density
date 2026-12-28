# A last-second backup protects GITT voltage precision

With a two-hour prefix, scheduling **one backup reading at
second 7199** preserves **193 of 200** three-hour forecasts at
±10 mV after any single scheduled reading is lost. The regular
13-read clock preserves **190** under the same loss. Both clocks
preserve 193 when every scheduled reading arrives.
[Yuan and Stein archived measurements](https://doi.org/10.5281/zenodo.17201475) ·
[Previous sampling study](../12-02/yuan-gitt-sampling-findings.md)

| Two-hour clock | Scheduled reads | At ±10 mV with no loss | At ±10 mV after any one loss | Early shape exclusions with no loss | Early shape exclusions after any one loss |
|---|---:|---:|---:|---:|---:|
| Every ten minutes | 13 | 193 | 190 | 0 | 0 |
| Every ten minutes plus backup | 14 | 193 | 193 | 0 | 0 |
| Full first minute plus every ten minutes | 73 | 193 | 190 | 6 | 3 |
| Full first minute plus every ten minutes and backup | 74 | 193 | 193 | 6 | 3 |

Each missing timestamp is known. The midpoint precision checks
allow up to two additional arbitrary readings among those still
available and apply ±1 mV to the remaining readings and to the
held-out observation. All 200 held-out voltages remain compatible
with the modeled endpoint range for every tested dropout. The
three precision losses on the regular clock already occur when
second 6000, 6600 or 7200 is missing. The backed-up clock retains
each of the original 193 precise histories in all cases.

Detecting departures from the zero-discard shape remains a
separate acquisition problem. The 74-read clock retains all six
exclusions with no loss, and at least five for any **common**
dropout timestamp across the 200 rests. Three specific rests can
lose their diagnostic when a reading critical to that rest is
missing. File 13 step 82 needs second 28, file 14 step 82 needs
seconds 5 and 6, and file 16 step 80 needs seconds 3 and 4 for
the archived shape to remain excluded under the single-loss test.
The other three exclusions survive any dropout. The backup at
second 7199 leaves these early detection results unchanged.
[Method and scope](../../../../successors/yuan-gitt-single-drop-v1/README.md) ·
[Per-rest and per-time results](../../../../successors/yuan-gitt-single-drop-v1/results/study.json.gz)

The literal audit verifies 34,800 single-dropout cases and 800
complete-clock controls, with both discard allowances checked.
A Python 3.11 run reproduced the decompressed canonical bytes.
The independent bounds audit ran in Python 3.12. Both runs
used a read-only, network-denied Gitless export. The 25 native
tests also passed.
[Verification](yuan-gitt-single-drop-verification.json)

The comparison uses archived finite-rest measurements and four
prescribed clocks. Reliability under multiple missing readings,
actual instrument error and transfer to new specimens require
separate evidence.

## Reproduce the verification

```sh
python3.12 -B tools/verify_yuan_single_drop_export.py \
  --freeze-sha256 3405f46cd0df4b53afd6b6df013d8b0ccea3364d4e3ae3c7a97b902a9c4d8e5c \
  --study-sha256 bf1397ba58249cd96c90a545f93066a5feca19ed8079a37639b02ba128916188 \
  --replay-python python3.11 --audit-python python3.12
```
