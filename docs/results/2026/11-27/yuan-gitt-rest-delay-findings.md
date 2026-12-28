# Recorded voltage after 30 minutes and three hours of GITT rest

In the five long-rest files published by Yuan and Stein, 30 minutes
was enough to stay within **10 mV** of the three-hour sample for all
100 charging rests. **12 of 100 discharging rests** exceeded 10 mV
at 30 minutes, including eight after full one-hour pulses. Seven
discharging rests still exceeded 10 mV at two hours.
[Publisher archive and test description](https://zenodo.org/records/17201475)

| Delay after pulse | Rests with a later logged deviation over 10 mV | Largest absolute deviation from the same rest's three-hour sample |
| --- | ---: | ---: |
| 1 minute | 34 of 200 | 312.1 mV |
| 3 minutes | 27 of 200 | 248.5 mV |
| 10 minutes | 17 of 200 | 167.6 mV |
| 30 minutes | 12 of 200 | 99.7 mV |
| 1 hour | 9 of 200 | 62.3 mV |
| 2 hours | 7 of 200 | 22.9 mV |

The comparisons include the sample at the listed delay and every
subsequent sample through three hours. At 30 minutes the largest
remaining deviation after a full one-hour pulse was 74.3 mV.
The overall 99.7 mV case followed an 11 min 33.4 s discharge pulse
in file 16. It was also the last case to enter the 10 mV band for
the rest of the observed trace, at 2 h 30 min 37 s. At one hour,
two rests that were inside 1 mV at the landmark left that band
later before returning to the three-hour value.

In 40 rests the 60–180 s change was at most 1 mV. All 40 already
lay within 10 mV of their own three-hour voltage at 180 s. That
observed result pertains to these repeated pulses and the registered
thresholds. Each pulse is paired with its own later reading, with
no fitted charge alignment or assumed between-sample voltage.

The replay uses 200 rests from five archive files, including eight
shorter pulses, and checks the one-second sampling grid during each
rest. Repeated pulses share cell and campaign history. The reference
is a finite three-hour measurement. Measurement uncertainty,
equilibrium voltage, separate 30-minute runs and transfer across
independent specimens remain to be evaluated.

The owning study retains the publisher ZIP, verifies all 50,062,569
bytes against its published checksum, and records the first DNS
failure and the successful bounded download.
[Frozen method](../../../../successors/yuan-gitt-rest-delay-v1/README.md) ·
[Per-rest results](../../../../successors/yuan-gitt-rest-delay-v1/results/study.json)
