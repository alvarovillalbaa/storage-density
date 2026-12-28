# Periodic voltage reads and the 3.0 V floor

For a **0.5 s read period** and a **1 s response delay**, the minimum
common threshold on 67 eligible Stanford traces rises from
**3.040 to 3.049 V**. With the continuous threshold, three traces
can miss the 3.0 V floor for some phases. The mean worst-phase
work given up relative to the instant unbiased stop rises from
0.780 to 0.897 Wh per trace. The five original opening violations
remain outside the conditional comparison.
[Continuous comparator findings](stanford-switch-latency-findings.md)

## One-second response across read periods

| Read period (s) | Minimum common threshold (V) | Traces that can miss at 3.040 V | Mean worst-phase work given up (Wh) |
| ---: | ---: | ---: | ---: |
| 0.025 | 3.040 | 0 | 0.780 |
| 0.1 | 3.041 | 1 | 0.792 |
| 0.25 | 3.044 | 2 | 0.831 |
| 0.5 | 3.049 | 3 | 0.897 |
| 1 | 3.059 | 3 | 1.031 |
| 2 | Unavailable | 3 | — |
| 3 | Unavailable | 3 | — |

At a 0.5 s period, the binding LFP trace is cell 6 at 25 °C and
labeled 3C. Starting the read clock 0.424069 s after the first recorded
point gives a concrete missed phase at 3.048 V under the positive
bias endpoint. This trace touches 3.0 V at 2.910392 s, leaving
1.910392 s for the first qualifying read when response takes 1 s.
With a 2 s period, some phases give no read before that deadline
at any threshold. This occurs in eight of the 35 period–delay
pairs across the full eligible subset, with nine individual no-read cases.

## Exact phase coverage and work

At persistent +25 mV bias, every interval of true voltage at or below
the adjusted threshold contributes the phases represented by its
times modulo the read period. Covering the whole phase circle is
equivalent to getting a qualifying read by the command deadline
for every initial phase. At each feasible minimum the audit checks
coverage and verifies an actual failing phase one millivolt lower.
The sufficient guard that makes every read in the last full period
qualify agrees with the exact common threshold in all 27 feasible
period–delay pairs. Exact phase coverage lowers 32 individual
thresholds on one NCA trace, by up to 5 mV.

For the work comparison, persistent −25 mV bias gives the earliest
possible latch. Since its first qualifying time is a read for one
initial phase, the corresponding completion time attains the worst
work sacrifice for that trace. The pooled mean combines individual
worst phases. The independent audit checked all 2,345 phase cases
and integrated 1,809 common-guard work sacrifices with Simpson's
rule on affine voltage and current. [Protocol](../../../../successors/stanford-switch-cadence-v1/protocol.json) ·
[Exact results](../../../../successors/stanford-switch-cadence-v1/results/study.json) ·
[Verification](stanford-switch-cadence-verification.json)

The data come from galvanostatic standalone discharges. The test uses
a modeled read clock, a constant bias and linear interpolation between
archived measurements. A 25 ms modeled read period adds no measured
voltage resolution. Sub-sample voltage excursions, end-to-end switch
timing and connected-pack behavior still need measurements.
[Stanford discharge archive](https://data.mendeley.com/datasets/kxsbr4x3j2/2)
