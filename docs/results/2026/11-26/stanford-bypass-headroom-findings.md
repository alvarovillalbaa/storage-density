# A simultaneous first bypass can erase the energy gain

The exact first-cut analysis resolves all **62** previously
indeterminate results. In each, one admissible bias vector yields
positive work and another yields zero gain. All 112 guaranteed-gain
and 114 zero-gain results from the guarded comparison are preserved.
[Previous work bounds](stanford-bypass-guard-findings.md)

At ±25 mV per channel the outcome counts are identical for ideal
bypass and for 0.10 V of assumed drop per bypassed cell.

| Bus floor | Always gains | Gain depends on bias | Never gains |
|---:|---:|---:|---:|
| 12 V | 10 | 1 | 1 |
| 15 V | 3 | 8 | 1 |
| 18 V | 0 | 0 | 12 |

The 12 V bias-sensitive string is NCA at 25 °C and labeled 3C.
At one bias vector, cells 1, 4, 5 and 6 all hit their guarded
threshold at about 1.093487 Ah. With 0.10 V per bypassed cell, the
right-limit bus is about 5.826182 V, so bypass supplies no additional
work at 12 V. In the all-late cutoff case the same string gains
about 1.105 Wh at 12 V. For this model and drop, the attained minimum
headroom threshold is about 5.826182 V and the supremum is about
15.481726 V. The exact record preserves both as fractions.
[Exact event and thresholds](../../../../successors/stanford-bypass-headroom-v1/results/study.json)

At ±50 mV, four strings always gain at 12 V and one at 15 V. At
18 V gain remains impossible for any tested bias width and either
loss. The largest sharp headroom supremum across the ideal-bypass
cases is below 17.311 V. Two infima are excluded limits, both
for the 25 °C labeled 1C LFP case at ±10 mV. At a floor equal to
an excluded infimum, every individual admissible bias still gives
positive gain, with no common positive headroom margin.

The result determines the sign of work gain for instantaneous
permanent bypass on the archived stand-alone charge trajectories.
The energy gain in Wh across each continuous bias box, delays,
converter behavior at matched load power and a physical connected
string remain open. [Discharge data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

[Protocol](../../../../successors/stanford-bypass-headroom-v1/protocol.json) ·
[Verification](stanford-bypass-headroom-verification.json)
