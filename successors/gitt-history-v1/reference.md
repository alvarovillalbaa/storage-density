# Can prior-pulse diffusion resolve a shared-slope mismatch?

Retain the two source-clock pulse and relaxation windows from the
[isolated-pulse study](../gitt-shared-slope-v1/reference.md). In the
semi-infinite model, a pulse starting at `a_i` and stopping at `b_i`
contributes `sqrt(t-a_i) - sqrt(t-b_i)` once it has stopped. During the
current pulse, its second term is absent. Linear superposition adds
these terms from the earlier pulses in the same trace. Each earlier
term has its own nonnegative relative multiplier `lambda_i`.
The whole coordinate is multiplied by the same signed voltage slope
on the loaded and relaxation branches. Their offsets remain separate.
The single-pulse coordinate has experimental precedent in
diffusion-limited material samples. [Kang et al.](https://doi.org/10.1149/1945-7111/ac3939)

For the main exclusion question, let each earlier multiplier vary
independently in `[0,2]`. This is an authored amplitude sensitivity
and includes the old model at all multipliers zero. It permits past
effective amplitudes to differ from the current pulse without adding
independent signed voltage trends. Keep the observed sample-gap clocks
for the current and all earlier pulses. The first pulse has no observed
onset lower bound and its onset may be any finite time at or before
the first active sample. This model includes no unknown pulses before
that first pulse and uses the source current thresholds.

## A whole-history outer interval

For a fixed pair of samples at `t_1 < t_2`, let
`d_e = sqrt(t_2-e) - sqrt(t_1-e)`. For earlier edges `e`,
`d_e` is positive and increases in the edge time. As `e` tends
to minus infinity, `d_e` tends to zero. For the current pulse `i`
and complete prior pulses `j < i`, the coordinate difference is

```text
chronological loaded difference:
  d_(a_i) - sum_j lambda_j (d_(b_j)-d_(a_j))
reverse-chronological rest difference:
  d_(b_i)-d_(a_i) + sum_j lambda_j (d_(b_j)-d_(a_j)).
```

The previous pulse boxes are disjoint in time. Each prior contribution
in parentheses is nonnegative. Thus the smallest loaded difference
uses the earliest current onset and the largest cumulative tail.
The largest loaded difference uses the latest current onset and
zero tail. The smallest rest difference uses the usual current
clock corners and a zero tail. The largest uses the opposite corners
and the largest tail. A largest-tail corner puts each old stop at
its latest time and each old onset at its earliest, with all relative
multipliers at two. For the unknown first onset use the limiting
zero difference, which is valid for a bound on all finite onsets.

For strict positivity on the loaded window, note that
`sum_j(d_(b_j)-d_(a_j)) <= d_(b_(i-1))` by telescoping the
differences over the disjoint edges. The analogous inequality for
derivatives with respect to `t` uses `1/(2 sqrt(t-e))`, also
increasing in `e`. With maximum relative gain two, positivity
follows from `t - b_(i-1)^+ > 4(t - a_i^-)`. The left-minus-right
side decreases in `t`, so the calculation checks it at the end of
the active window. This verifies the denominator sign at all covered
clocks and amplitudes. Rest differences remain strictly positive.

At a fixed residual tolerance, every positive coordinate gap gives
the same slope inequalities as the parent via elimination of the
branch offset. Using the conservative extrema for each signed ratio
and intersecting the resulting ranges gives a necessary outer
interval. A disjoint intersection excludes every allowed history.
Finite-clock witnesses use sample-gap midpoints, a first onset at the
first observed active sample, and registered common positive ratios.
These are admissible examples of the larger box. Cases with overlapping
outer intervals and no witness remain unresolved. A prior isolated-pulse
certificate is inherited by setting all tail weights to zero.

## A directional obstruction without the amplitude cap

Some isolated-pulse exclusions have an active upper slope bound below
the rest lower slope bound. If the isolated upper rest bound is
negative, its supporting pair forces the shared slope `m < 0` for
every nonnegative history. The rest coordinate gap is always positive.
The active gap can only decrease from its isolated value, while the
rest gap can only increase. With `m < 0`, the two cited constraints
move in the direction that keeps the bounds disjoint. More explicitly,
the active requirement `m D_A <= deltaV_A + 2 epsilon < 0` implies
the same requirement with the larger isolated upper gap. The rest
requirement `deltaV_R - 2 epsilon <= m D_R` implies the same
requirement with the smaller isolated lower gap. The two isolated
bounds therefore remain valid. This argument does not need a positive
loaded gap at otherwise inadmissible weights. It covers unrestricted
finite nonnegative prior-pulse multipliers for these directional cases.

The audit checks the new outer endpoints by independent rationalized
root differences and checks all points for each new finite witness.
The previously frozen supporting pairs certify the directional
exclusions. The test concerns one linear square-root diffusion family
and conditional sample times in a full cell. Real metrology,
pre-record concentration profiles, other relaxation processes and
electrode-specific physical diffusivity remain open.
