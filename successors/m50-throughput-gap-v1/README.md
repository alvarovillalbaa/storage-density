# LG M50 terminal energy gap by transferred charge

Read the [frozen protocol](protocol.json) for the five bands, two endpoint
alignments and the registered comparison. The curves come from the
[Chen et al. LG M50 archive](https://zenodo.org/records/4032561), published
under CC BY 4.0. The bytes, procedure and whole-curve integrals are inherited
from the [terminal energy recovery study](../m50-energy-recovery-v1/README.md).

For two consecutive samples separated by hours `dt`, the interval charge is
`dt * (I0 + I1) / 2`. The full integral of the voltage chord over that
charge differs from the integral of time-linear current times time-linear
voltage by `dt * (I1 - I0) * (V1 - V0) / 12`, with the correction added
to the chord integral. The time-linear curve's voltage as a function of
charge has curvature of constant sign on each interval with positive
current. The difference from the chord therefore has constant sign and
its full absolute area bounds the absolute error on any subinterval.
The bound captures the choice between these two deterministic interpolants.

Run `python3 -B run.py replay --freeze-sha256 SHA256` from this directory
with the digest in the [verification receipt](../../docs/results/2026/11-25/m50-throughput-gap-verification.json).
The replay uses pinned local bytes and Python's standard library.
