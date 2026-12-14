# Switching delay and the 3.0 V floor in standalone discharge traces

Five of 72 traces were already below **3.0 V at the first recorded
discharge sample**. All five were at 5 °C and labeled 3C. Four were
LFP and one was NCA. Their opening readings ranged from 2.635 to
2.971 V. A command issued during the observed interval cannot protect
the full roster from an opening violation. The prior work calculation
treats such an opening as an immediate cutoff. This study records it
as a failed floor certificate from the start of the model.
[Preserved first attempt](../../../../successors/stanford-switch-latency-v1/results/first-attempt-failure.json) ·
[Prior work calculation](stanford-bypass-minimum-findings.md)

## Delay tradeoff for the eligible traces

The remaining **67 traces** begin above the floor and reach it within
the observed interval. With a persistent ±25 mV readout bias, a 1 s
switch response takes a minimum common threshold of **3.040 V** on a
1 mV grid. That adds 15 mV to the bias-only margin. Under the early
bias endpoint, this common threshold gives up **0.188 Wh per trace**
on average beyond the loss from each trace's own minimum threshold.
The floor touch and terminal work use linear interpolation of voltage
and current on the archived time grid.

| Fixed delay | Minimum shared threshold | Mean work given up versus an unbiased instant stop | Extra loss versus trace-specific thresholds | Too late from the first sample |
| ---: | ---: | ---: | ---: | ---: |
| 0 s | 3.025 V | 0.583 Wh | 0 Wh | 0 |
| 0.1 s | 3.027 V | 0.609 Wh | 0.014 Wh | 0 |
| 0.5 s | 3.032 V | 0.676 Wh | 0.083 Wh | 0 |
| 1 s | 3.040 V | 0.780 Wh | 0.188 Wh | 0 |
| 2 s | 3.059 V | 1.025 Wh | 0.434 Wh | 0 |
| 5 s | Unavailable | — | — | 2 |
| 10 s | Unavailable | — | — | 3 |

At 5 s, LFP cells 5 and 6 from the 25 °C, labeled 3C group reach
the floor 4.546 s and 2.910 s after their first recorded sample. A
time-zero command also misses those two deadlines. At 10 s a third cell
from the same group misses. On the fixed eligible subset, a 10 mV
guard above the bias-only threshold supports 0.737 s of delay. A
50 mV guard supports 2.719 s. The earliest observed floor touch caps
any threshold's delay at 2.910 s.

## Evidence and scope

The analysis reuses the 154,170 selected samples from Edoardo Catenaro
and Simona Onori's galvanostatic discharge archive. The 72 traces
include repeated conditions for the same cells. The independent
Decimal audit verifies all opening states, rejects one millivolt less
in each of 464 feasible trace-delay cases, and checks 2,512 bias
endpoints. A read-only, network-disabled Python 3.11 source tree
reproduces the Python 3.12 result byte for byte. [Stanford data v2](https://data.mendeley.com/datasets/kxsbr4x3j2/2) ·
[Protocol](../../../../successors/stanford-switch-latency-v1.0.1/protocol.json) ·
[Machine results](../../../../successors/stanford-switch-latency-v1.0.1/results/study.json) ·
[Verification](stanford-switch-latency-verification.json)

The calculation models a continuous comparator, a constant bias
and a fixed delay on standalone measured curves. Its eligible roster
uses retrospective floor touches. Sub-sample timing, pre-sample
voltage, actual switch dynamics and connected-pack operation remain
unverified.
