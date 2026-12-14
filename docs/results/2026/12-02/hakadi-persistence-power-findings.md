# Terminal power with a sustained Hakadi cutoff

The earlier persistence study found enough work at the two inherited
critical cutoffs once the isolated initial contacts were ignored. This
successor computes the minimum summed terminal voltage up to first-cell
stop, using the same fixed reference current, independent ±25 mV
cutoff offsets and up to 50 mAh initial advance of either cell.
[Energy comparison](hakadi-cutoff-persistence-findings.md) ·
[Method](../../../../successors/hakadi-persistence-power-v1/README.md)

For power, both cells use the lower threshold offsets, which permit
the longest prefixes. For work, the upper offsets stop the pair
earliest. The cell charges can differ by at most 50 mAh, so the two
independently lowest voltages give a lower bound. A feasible pair of
charge coordinates supplies an upper bound on the actual minimum.
At 814 of the 830 voltage and persistence probes the resulting
enclosure is at most 2 nW wide per pair. The other 16 enclosures
are retained. The widest is 0.058139 W per pair.

At the previous critical cutoffs and inherited derating factors,
the traced power is below 1,015 W for every persistence from
1 ms through 2 s equivalent. At 1 ms the two upper power bounds
already fall below the rating. Longer persistence can only extend
the prefixes over which the voltage minimum is taken.

| Rate and previous nominal cutoff | Power at 100 ms equivalent (AC W) | Work at 100 ms equivalent (AC Wh) |
|---|---:|---:|
| 1C, 3.7113 V | 1,014.944931 | 54.813745 |
| 2C, 3.5098 V | 1,014.970874 | 54.784015 |

These are rounded model values. The joint analysis reoptimizes the
nominal voltage and covers the continuous duration domain when
checking the minimum whole-string counts. [TalTech sizing](../../../../../energy-orchestration/docs/results/2026/12-02/solar-hakadi-persistence-findings.md)

## Verification

The amended audit independently clipped the original segments,
integrated the four source traces and checked all 830 power and work
probes, 32 minimax bounds and 16 inherited-cutoff comparisons.
The first audit failed at an exact charge match because its interval
inversion kept one outward bound when the match was known exactly.
Audit 1.0.1 collapses that interval at exact equality. The original
freeze, results and failed audit are preserved. The result replays
byte for byte and both staged processes reject an altered result hash.
[First audit failure](hakadi-persistence-power-first-audit.json) ·
[Verification](hakadi-persistence-power-verification.json)

The calculation reconstructs voltage from the two separately measured
cells at each rate. The reference current and equivalent persistence
clock are model inputs. Connected pack behavior, charge acceptance and
converter voltage compatibility remain open.
[Measurement archive](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650)

```sh
python3.12 -B tools/verify_hakadi_persistence_power_v101.py \
  --replay-python python3.11 --audit-python python3.12
```
