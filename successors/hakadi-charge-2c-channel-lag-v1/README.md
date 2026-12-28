# Voltage-to-current timing offset on the post-2C witness

The [start-offset study](../hakadi-charge-2c-jitter-v1/README.md)
moves each current and voltage record together. This successor
retains its common witness and additionally lets each voltage
channel move independently relative to its own current channel.
The approximately 20 ms delay described by the
[instrument notes](https://github.com/MaxMax-embedded/hakadi_soidum_ion_18650#measurement-equipment)
motivates the first nonzero sensitivity radius. The sign and
actual delay of each recording require calibration.

At current time `t`, bound voltage below by the minimum over
`[t - lag, t + lag]`. Split time at native current knots and
at shifted voltage knots. Between these events, the minimum
voltage is the lower envelope of two affine endpoint values
and, when present, the constant minimum of the interior
voltage knots. Include their exact intersections. Since current
is positive after the downward bias, integrating its product with
the envelope bounds every feasible lag. The rolling mean is
cubic between changes in its endpoint segments. Its Bernstein
controls bound the minimum over uncertain starts. The actual
sampled constant-lag cases provide an upper bound on the
worst constant-lag power. Use the maximum of the original
voltage over the whole expanded support for the cap check.

The current-quarter witness carries forward because only
the voltage channel moves. The earlier global exclusion
at the next start-radius tick also carries forward because
all lag sets include zero. Where the common witness passes, the
two certificates close the start-radius grid under the additional
lag. This study checks the witness at six specified lag radii.
The audit checks envelope knots and interior points against
direct interpolation and uses the independent exact quadrature.

Replay using `tools/verify_hakadi_quarter_exact.py --post-2c-channel-lag`
with the freeze and study hashes. Operational timing and
simultaneous charge availability in a connected pack are
separate empirical questions.
