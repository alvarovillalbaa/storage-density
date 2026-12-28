# Continuous residuals between Hakadi charge anchors

This study extends the eight-anchor fits between 0.15 and 1.20 Ah
without changing any fitted parameter. The evaluation includes the
archived zero-gain control and each specimen's separate and common
gain witnesses from both pulse windows.

For nominal extracted charge `q` and frozen translation `s`,
the residual is

```text
V1(q+s) - V2(q+s) - g R(q) [I2(q+s) - I1(q+s)] - offset - slope (q-q0)
```

`q0` is the first anchor. Static voltage and current come from
linear interpolation at the translated charge. Pulse resistance
comes from linear interpolation in the original nominal charge
coordinate. All parameters and the nominal pulse charge convention
come from the earlier studies.

Each gap is partitioned at both shifted static knot sets and all
nominal pulse knots. The residual is quadratic between knots
because it contains a product of two linear interpolants. The
extrema occur at the endpoints or at a stationary point. Exact
rational evaluations certify those candidates. The signed
voltage residual integrated over charge has units Wh. Sum the
exact per-segment integrals after rounding down and up separately
to a pico watt-hour. The resulting bounds enclose the matched-charge
terminal-work difference error, with no assumption that the first
or last charge is a voltage cutoff.

The independent implementation reconstructs the literal pulse
summaries and charge coordinates, derives the quadratic from three
direct residual evaluations, and uses Simpson integration. Both
implementations first reconcile the original anchor residuals.
The continuous support uses the same archived specimens, so the
results are a within-archive interpolation diagnostic.

Run `run_continuous.py seal` once. `capture` requires the printed
freeze digest. `replay` and `audit` also require the study digest.
