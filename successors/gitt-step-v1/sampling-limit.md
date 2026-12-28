# A finite-sampling resistance ambiguity

This authored one-RC example illustrates a specific observation limit. It does
not use measured data or assert that every GITT identification problem fails.

Assume constant equilibrium reference U=4 V, discharge current I=1 A held long
enough to establish polarization, and tau=100 s. The last active sample is at
t=-20 s with V=3.8 V. The first rest sample is at t=0. The exact switch happens
at t=-d, between those observations. For either d=1 s or d=10 s, choose

```text
Rp(d) = 0.1 exp(d/100) ohm
R0(d) = 0.2 - Rp(d) ohm
V_before = 4 - (R0+Rp) = 3.8 V
V_rest(t) = 4 - Rp(d) exp(-(t+d)/100)
          = 4 - 0.1 exp(-t/100) V, for t >= 0
```

Both R0 and Rp are positive. The two switch times lie strictly inside the same
recorded sample bracket. Every recorded current and voltage is identical,
including the entire post-rest curve, despite R0 being about 0.098995 ohm and
0.089483 ohm. The first recorded recovery ratio is 0.1 ohm in both families.
At t=60 s it is about 0.145119 ohm, reflecting the authored RC relaxation.

The identity follows from the exponential addition law. The preparation checks
it separately with Decimal80 at t=0,1,10,60 s and compares eight primary sampling
ratios against the reference within 2e-15 ohm. The Decimal identity tolerance is
1e-70 V; printed results use 40 decimal places. These tolerances concern
arithmetic only and do not represent measurement uncertainty.

Unknown switch time alone creates this ambiguity even under steady polarization
and constant U. General measured records may also contain prior polarization,
current ramps, OCV variation, timestamps with finite resolution and sensor
response. Accordingly the protocol preserves source indices, signed voltage
change, removed current amplitude, actual delay and sample-bracket width. It
calls their quotient an apparent recovery ratio. Neither this ratio nor a finite
rest endpoint establishes pure ohmic R0 or equilibrium.
