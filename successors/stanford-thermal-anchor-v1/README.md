# Surface-temperature forecasts with an early 3C reading

Compare a calibrated 1C-to-3C forecast with a single surface-temperature
update after 60 or 120 seconds at 3C. Also compare persistence after that
same reading. Include all 36 archived 3C records at labeled 5 and 25 °C.
This retrospective study uses the paired 1C cooling constants and
rounding from the [frozen parent](../stanford-thermal-scaling-v1/README.md).
[Stanford data archive](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

## Bound across cooling time constants

Let `x = exp(-anchor_time / tau)`, and let `T0` and `T1` be the origin
and anchor readings. Any solution of `dT/dt = (Ta-T)/tau + a` with fixed
`Ta` and fixed signed `a` that interpolates those readings must have
`T(n) = T1 + (T1-T0) * (x + ... + x^(n-1))` at an integer multiple `n`
of the anchor time. The recurrence gives this identity because the
first increment is `T1-T0` and successive increments have ratio `x`.
The closed range has endpoints `T1` and `n*T1-(n-1)*T0`. Allowing any
signed `a` gives a necessary range even for a more restrictive fit with
a nonnegative source. The endpoints also describe the limiting cases.

For a target reading `Ty`, the two signed differences from these
endpoints have independent-error radii `2*d` and `2*n*d` when each
reading has absolute error at most `d`. If both differences retain a
strict common sign, every passive time constant misses in the same
direction by at least the smaller guaranteed difference. This excludes
the constant-source model family under the stated assumptions. A case
inside the range can still fail a model with a specified cooling constant
or a nonnegative source. The 0.25 and 0.50 K bounds are sensitivity
settings. Interpolated readings are treated as measurements at the
registered times, with sensitivity applied to those interpolated values.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B study.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit.py
```

[Protocol](protocol.json) ·
[Findings](../../docs/results/2026/11-26/stanford-thermal-anchor-findings.md) ·
[Verification](../../docs/results/2026/11-26/stanford-thermal-anchor-verification.json)
