# Voltage readout error reduces guaranteed series bypass gain

With independent ±25 mV readout errors, the guarded model certifies
positive bypass gain in **10 of 12** reconstructed strings at a 12 V
bus floor and **3 of 12** at 15 V. The same counts hold with ideal
bypass and with 0.10 V of assumed drop per bypassed cell. The
zero-error counts were 11 and 10 respectively. Both policies use a
3.025 V decision threshold in this sensitivity, so each first
cell decision occurs at a true voltage between 3.000 and 3.050 V
or at initialization if the cell already fails the threshold.
[Stand-alone Stanford discharges](https://data.mendeley.com/datasets/kxsbr4x3j2/2) ·
[Zero-error comparison](stanford-series-bypass-findings.md)

| Bus floor | Guaranteed gain / unresolved / exact zero | Mean gain bounds, ideal bypass (Wh) | Mean gain bounds, 0.10 V drop (Wh) |
|---:|:---:|---:|---:|
| 12 V | 10 / 1 / 1 | [2.537, 9.281] | [2.508, 8.941] |
| 15 V | 3 / 8 / 1 | [1.084, 7.132] | [1.078, 7.115] |
| 18 V | 0 / 0 / 12 | [0, 0] | [0, 0] |

The mean bounds are rounded outward and cover every modeled offset
vector. They need not be attained by a single vector because the
two policies share the same offsets. At 12 V and 0.10 V drop the
25 °C labeled 3C NCA string remains unresolved. Both uniform offset
corners and both alternating patterns recover work there, while the
lower bound over all offsets stays at zero. The cold labeled 3C LFP
string has exact zero gain at 12 V. One other bound is small. For
25 °C labeled 3C LFP at 12 V with drop, the guaranteed gain is only
about 0.00082 Wh.

At ±50 mV the guaranteed counts fall to four at 12 V and one at
15 V. At 18 V there is exact zero gain over every modeled width and
loss. Even with ideal bypass and ±50 mV, the largest upper bound
on voltage just after the first removal is below 17.311 V.

The 72-digit Decimal reconstruction re-read 154,170 source samples
and checked all 288 arms and 24 alternating-error witnesses. The
zero-error comparison matches all 72 relevant scores from the
parent. The error widths and bypass loss are modeled sensitivities.
Bus measurement error, decision latency, changing load power,
coupled cell trajectories and connected-pack tests remain open.

[Protocol](../../../../successors/stanford-bypass-guard-v1/protocol.json) ·
[Exact results](../../../../successors/stanford-bypass-guard-v1/results/study.json) ·
[Verification](stanford-bypass-guard-verification.json)
