# Exact guarantee on guarded series-bypass work

With ±25 mV of independent readout bias and a loss of 0.10 V per
bypassed cell, the mean guaranteed extra work across the 12 reconstructed
strings is **2.508 Wh at a 12 V converter floor** and **1.078 Wh at 15 V**.
At 18 V every attainable gain is zero. Each mean takes the worst bias
for its own string. [Prior upper bounds](stanford-bypass-work-findings.md)

| Bus floor | Strings with positive margin | Mean sharp lower bound | Mean sharp upper bound | Mean improvement over prior lower bound |
|---:|---:|---:|---:|---:|
| 12 V | 10/12 | 2.508404 Wh | 8.195485 Wh | 0.347 mWh |
| 15 V | 3/12 | 1.078193 Wh | 6.369035 Wh | 0 mWh |
| 18 V | 0/12 | 0 Wh | 0 Wh | 0 mWh |

The earlier lower enclosure is sharp in **282 of 288** arms. All six
improvements involve labeled 1C LFP at a 12 V floor. The corrected
infima in those arms are approached without being attained. For the
25 °C LFP string at ±25 mV and 0.10 V drop, the lower bound rises from
2.406589 Wh to 2.409517 Wh. The upper bound is 25.012028 Wh. One limiting
schedule removes cell 6 just before 1.234540 Ah and removes cell 5 just
after 1.235472 Ah. These endpoints come from first-passage windows on
the archived cell curves. [Exact case records](../../../../successors/stanford-bypass-minimum-v1/results/study.json)

A positive result can leave little practical margin. For the 25 °C
LFP string at labeled 3C, the smallest attainable gain under the same
12 V settings is only 0.821 mWh. The process verifies the full bias
box by enumerating the earliest feasible cut schedules and checking
them independently on raw voltage chords. It reuses the proven first-cut
classification for the 176 arms that admit zero gain.

Edoardo Catenaro and Simona Onori recorded the individual galvanostatic
curves used here. The reconstructed string assumes a common extracted
charge coordinate, instantaneous permanent bypass and a constant
voltage drop per removed cell. The sharp bounds apply to that model.
Finite switching, fixed-power conversion, pack measurements and the
effect of bias distributions remain open.
[Stanford data, version 2](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

[Protocol](../../../../successors/stanford-bypass-minimum-v1/protocol.json) ·
[Verification](stanford-bypass-minimum-verification.json)
