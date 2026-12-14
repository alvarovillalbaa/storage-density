# Cell bypass needs voltage headroom to recover series work

With a 3.0 V individual cutoff and ideal bypass, **11 of 12 reconstructed
six-cell strings** recover terminal work when the output can fall to
12 V. The mean gain is **4.794 Wh**, with a maximum of 14.254 Wh. At an
18 V output floor, the gain is zero in all 12 strings. The results
reuse separately recorded Stanford cell discharges at matched nominal
conditions. [Stanford data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

| String voltage floor | Strings with positive gain | Mean gain (Wh) | Maximum gain (Wh) | Mean fraction of missed work recovered |
|---:|---:|---:|---:|---:|
| 12 V | 11/12 | 4.794 | 14.254 | 54.13% |
| 15 V | 10/12 | 2.645 | 13.375 | 25.76% |
| 18 V | 0/12 | 0 | 0 | 0% |

Each row compares the same cell and output thresholds with the
stop-on-first policy. The recovery fraction divides gain by the
difference between the independently usable cell work and the fixed
string work. The table averages those fractions across all twelve
cases. The theoretical no-floor, zero-loss control recovers all that
missed work in every case at 2.7, 3.0 and 3.2 V.

At the 3.0 V individual cutoff, the exact upper limit on string floor
for any recovery ranges from 6.609 V for LFP at 5 °C and labeled 3C
to 16.846 V for NCA at 5 °C and labeled 1C. The limit is strict and
uses the voltage immediately after the first removal together with
the lowest voltage before that event. Even perfect switching cannot
sustain the 18 V floor in these records. At 12 V, deducting a modeled
0.10 V per bypassed cell reduces average gain from 4.794 to 4.455 Wh.
Eleven strings still gain energy.

The replay keeps individual charge traces unchanged as cells leave
the string. It tests uninterrupted terminal service at a fixed output
floor and the labeled current conditions. A comparison at equal load
power would require converter behavior and connected-string data.
Switching transients, thermal interaction, continuous current response
and physical protection remain unverified. [Reconfiguration context](https://rtcl.eecs.umich.edu/rtclweb/assets/publications/2017/CSR-TCPS1.pdf)

[Protocol](../../../../successors/stanford-series-bypass-v1/protocol.json) ·
[Exact results](../../../../successors/stanford-series-bypass-v1/results/study.json) ·
[Verification](stanford-series-bypass-verification.json)
