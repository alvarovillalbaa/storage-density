# Sharp attainable upper bound on guarded bypass work

At ±25 mV per readout and 0.10 V of loss per bypassed cell, the mean
maximum extra work falls to **8.195 Wh at a 12 V converter floor** and
**6.369 Wh at 15 V**. Each mean is over the same 12 reconstructed
strings. The exact calculation reduces the previous upper envelope by
**0.745 Wh on average** at both floors and tightens it for ten strings
at each floor. [Guarded work envelopes](stanford-bypass-guard-findings.md)

| Bus floor | Previous mean upper envelope | Exact mean of individual maxima | Strings with a positive maximum | Strings with a tighter upper bound |
|---:|---:|---:|---:|---:|
| 12 V | 8.941 Wh | 8.195 Wh | 11/12 | 10/12 |
| 15 V | 7.114 Wh | 6.369 Wh | 11/12 | 10/12 |
| 18 V | 0 Wh | 0 Wh | 0/12 | 0/12 |

All 288 maxima are attained within their own bias boxes. In 120 arms,
the maximizing schedule gains strictly more than both the all-early
and all-late schedules. Those same 120 arms tighten the previous upper
envelope. At 25 °C and labeled 3C, the NCA string can gain 3.406 Wh
at a 12 V floor and a 0.10 V drop under ±25 mV bias. One attainable
schedule first removes cell 5 at about 0.943573 Ah and leaves the other
cutoffs as late as allowed. The two uniform corners give at most
1.405 Wh. The earlier first-cut study exhibited another admissible bias
with zero gain in this same arm. [Zero-gain witness](stanford-bypass-headroom-findings.md)

For a given first cutoff, keeping every remaining cell active until
its latest permitted removal maximizes subsequent work. The search
therefore evaluates one first cell at a time up to the earliest latest
cutoff, plus the schedule with all mandatory removals at that deadline.
The independent audit integrates each admissible chord from its first
possible starting point to the first converter stop. It checks both
attainment and the selected schedule against the 154,170 archive samples.

The archived voltage curves come from individual constant-current
discharges by Edoardo Catenaro and Simona Onori. The reconstructed strings
assume instantaneous bypass, constant drop and the recorded charge
trajectories. The comparison quantifies attainable work under the most
favorable allowed errors. Minimum positive gains, finite switching,
fixed-power operation and connected-string measurements remain open.
[Stanford data, version 2](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

The initial capture completed analysis but hit a disk-space error before
writing the result. A first recovery also stopped at an undersized temporary
allocation check. Both failures and the original attempt marker remain
archived. The result and independent replay use the original frozen method.
[Capture failure](../../../../successors/stanford-bypass-work-v1/results/first-attempt-failure.json) ·
[Recovery failure](../../../../successors/stanford-bypass-work-v1/results/recovery-attempt-failure.json)

[Protocol](../../../../successors/stanford-bypass-work-v1/protocol.json) ·
[Exact results](../../../../successors/stanford-bypass-work-v1/results/study.json) ·
[Verification](stanford-bypass-work-verification.json)
