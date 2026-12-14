# Mapping the sign of Warwick cold-energy transfer error

At the same nominal cutoff, compare each 2C cell's observed cold energy
with its own warm energy scaled by the measured cold-to-warm ratio of a
1C donor. The archive has four donors, four targets and two cold setpoints.
The preceding study scored three cutoffs. This successor certifies ranges
through the full 2.7–3.2 V comparison domain. [Publisher archive](https://zenodo.org/records/4864437)

First-crossing energy is nonincreasing in the requested threshold because
the current and voltage are positive and a higher threshold stops at the
same or an earlier time. For any closed 1 mV interval the endpoint
energies enclose every first-crossing energy inside it. Cross-multiplying
by positive donor-warm energy gives an exact sign test for the transfer error.
Separate calculations translate each interval under a shared calibration
offset, allow four independently varying offsets, and finally allow all
independent offsets and observed repeat choices. Certified positive or
negative ranges hold everywhere indicated. A both-signs range certifies
that every cutoff in that range admits realizations of both strict signs.

The code retains unresolved bins and verifies parity with the accepted
three-cutoff study. The audit reads the publisher ZIP independently,
integrates linear voltage/current with exact Simpson quadrature and checks
the reported map from energy-ratio bounds. Grid resolution limits the sign
certificates and unresolved bins can contain multiple transitions.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --archive /path/to/publisher.zip --freeze-sha256 <recorded-pin>
python3.12 -B audit.py /path/to/publisher.zip
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-25/warwick-cutoff-map-findings.md) · [Verification](../../docs/results/2026/11-25/warwick-cutoff-map-verification.json)
