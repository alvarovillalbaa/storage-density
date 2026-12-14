# Cold cutoff gains recover crossings and predict them early

The cutoff gain learned on nominal **1 A at 4 °C** transfers to four
unused cells nominally discharged at **2 A at 4 °C** in the NASA
archive. The monotone one-RC shape with that gain recovers **70 of
72** recorded 2.7 V crossings, up from three with gain one. It puts
**2 of 72** within one minute. All 70 paired estimates are early,
by a mean of **1,020 seconds**. Their mean terminal energy error is
**−1.97 Wh**. One of the three recordings ending above the threshold
has a predicted crossing.
[Protocol](../../../../successors/nasa-cutoff-holdout-v1/protocol.json) ·
[Source acquisition](../../../../successors/nasa-cutoff-holdout-v1/source/acquisition.json) ·
[NASA dataset](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets)

The best one-minute count is **10 of 72** for the monotone Rint
shape with the cold cutoff gain. These events come from B0049
(four), B0050 (one) and B0051 (five). The cold full-curve gain on
the monotone one-RC shape puts eight crossings within one minute.
The gains derived from the 24 °C pulsed cells reach at most three
crossings per model and one within one minute.

## Paired crossings and one-minute hits

Each entry gives paired crossings followed by hits within the
fixed 60-second window. Every column uses the same 72 measured
crossings as its denominator.

| Voltage shape | Gain one | Cold curve gain | Cold cutoff gain | Pulsed curve gain | Pulsed cutoff gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| Monotone Rint | 1 / 0 | 13 / 1 | 67 / 10 | 1 / 0 | 3 / 1 |
| Monotone one-RC | 3 / 0 | 53 / 8 | 70 / 2 | 3 / 0 | 3 / 0 |
| Quadratic Rint | 0 / 0 | 27 / 1 | 41 / 3 | 0 / 0 | 2 / 0 |
| Quadratic one-RC | 2 / 0 | 36 / 3 | 48 / 4 | 2 / 0 | 3 / 0 |

The four source histories supply 100 discharges and 23,736 samples.
Of the 25 records starting at or below 2.7 V, four come from B0050
and 21 from B0052. Three records starting above the threshold are
right-censored. These 28 cases retain their own dispositions. The
source documents abnormal low-voltage discharges and an interruption
of the experiment. The nominal 2 A setting does not imply that every
record follows that current. The report preserves the observed current
extrema and sample means for each discharge.
[Per-cell and per-discharge results](../../../../successors/nasa-cutoff-holdout-v1/results/study.json)

The protocol selected the smallest disjoint source package before
any of its measurements were decoded. The measured first voltage
and archived current path initialize and drive each forecast. The
held-out voltage after initialization scores it. All 400 prior
discharge traces have distinct hashes and none matches a held-out
trace. Physical cell, current and history differences remain coupled.
This is within-program cell transfer evidence. Timing under a
prospectively known current schedule remains untested.

An independent Decimal80 calculation checks all 2,000 cutoff roles.
Python 3.11 and 3.12 reproduce the study and audit byte for byte.
[Audit](../../../../successors/nasa-cutoff-holdout-v1/results/audit.json) ·
[Verification](nasa-cutoff-holdout-verification.json)
