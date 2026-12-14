# Higher-current terminal energy gap spans the shared charge window

The lowest fifth of shared charge accounted for **17.0–17.5%** of the
additional terminal energy gap at nominal 5 A relative to 0.5 A across
three LG M50 cells and two endpoint alignments. The registered hypothesis
that this fifth would contribute above its 20% share failed in all six
comparisons. Every band contributed a positive increment. The second
fifth had the largest increase in each comparison.
[Published LG M50 records](https://zenodo.org/records/4032561) ·
[Frozen protocol](../../../../successors/m50-throughput-gap-v1/protocol.json)

Each band below covers one fifth of the common observed charge in its
cycle, ordered from the depleted end toward the full end. The entries
show the minimum and maximum across the three cells.

| Shared-charge band | Extra gap, bottom aligned (Wh) | Extra gap, top aligned (Wh) |
|---:|---:|---:|
| 0–20% | 0.163–0.171 | 0.157–0.166 |
| 20–40% | 0.198–0.206 | 0.196–0.205 |
| 40–60% | 0.195–0.204 | 0.194–0.202 |
| 60–80% | 0.193–0.201 | 0.192–0.200 |
| 80–100% | 0.188–0.195 | 0.187–0.194 |
| Whole common window | 0.937–0.977 | 0.926–0.968 |

The unmatched endpoint remainder decreases the whole-cycle increase by
0.020–0.042 Wh, leaving an observed additional terminal gap of
0.898–0.948 Wh. On the matched window, the increase follows a drop of
1.140–1.202 Wh in delivered energy and a smaller drop of 0.203–0.234 Wh
in subsequent accepted energy. In the exact symmetric decomposition,
changes in the average voltage gap add 0.942–0.994 Wh, while the shorter
matched charge windows subtract 0.016–0.018 Wh.
[Exact ledger](../../../../successors/m50-throughput-gap-v1/results/study.json)

The lowest fifth falls short of a 20% contribution by 0.0233–0.0279 Wh.
The interpolation enclosure on that contrast is below 0.00000062 Wh in
all six cases. It bounds the difference between charge-linear voltage
interpolation and time-linear voltage and current interpolation on the
same sampled traces. All 9,905 active intervals reconcile to the earlier
integrals. Three 7.5 A discharges retain their missing-return status.
[Verification](m50-throughput-gap-verification.json)

Rates were tested in a fixed sequence in a single lab campaign. The
endpoint alignments use logged cumulative charge as a coordinate and
leave absolute state-of-charge alignment unobserved. Both interpolation
models use the same samples. Instrument uncertainty, irreversible heat,
electrode hysteresis and pack-level loss remain unmeasured by this
comparison.
