# Periodic boundaries divide the critical stiffness by four

For the one-dimensional regular-solution model, the minimum
energy with a periodic boundary at stiffness `b` equals the
minimum with free endpoints at `4b`, at every fixed mean.
Every positive critical stiffness and both endpoints of each
inherited threshold bracket therefore divide by four. In the
model's length convention, this doubles the critical domain
length at a fixed gradient length scale.
[Derivation and frozen method](../../../../successors/periodic-gradient-v1/README.md) ·
[Inherited free-endpoint brackets](../11-24/coexistence-brackets-findings.md)

| Verdict at the same numeric stiffness | Free endpoints | Periodic boundary |
|---|---:|---:|
| Uniform is the unique global minimum | 1,092 | 1,219 |
| An admissible field has lower energy than uniform | 308 | 207 |
| Unresolved within a threshold bracket | 70 | 44 |

Of the **127** newly certified unique uniform minima, **83**
had a lower-energy field with free endpoints and **44** were
unresolved there. Eighteen cases with a lower-energy field
under free endpoints move inside an unresolved periodic
bracket. Ten periodic cases still have a lower-energy field
even though every infinitesimal mode about uniform decays.

At interaction 3 and mean composition 1/2, the free threshold
is 2 and the periodic threshold is 1/2. At stiffness 1/2,
the free uniform field has a growing mode. The periodic
uniform field is the unique global minimum even at its
marginal first mode.

The proof cuts a periodic field into two equal arcs with the
same mean, then rescales both. Reflecting a free field gives
an attaining construction in the opposite direction. The
exact audit checks all 147 threshold views, 1,470 grid roles
and 20 lifted rational witnesses with 960 segments. The
result concerns the written dimensionless functional.
Material coefficients, physical geometry and battery-level
effects require separate evidence.
[Exact results](../../../../successors/periodic-gradient-v1/results/study.json) ·
[Replay and audit](periodic-gradient-verification.json)

To reproduce the receipt from the repository root, run
`python3.12 -B tools/verify_periodic_gradient.py` with
`--replay-python` pointing to an existing Python 3.11 executable
and `--freeze-sha256` and `--study-sha256` set to the receipt pins.
