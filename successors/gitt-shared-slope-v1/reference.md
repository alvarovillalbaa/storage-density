# One root-time slope across a pulse and its relaxation

For a semi-infinite linear diffusion model, the surface response to a
constant imposed flux starting at (a) is proportional to (sqrt{t-a}).
When the flux switches off at (b), superposition subtracts
(sqrt{t-b}). Under a locally linear voltage mapping and one effective
amplitude, the voltage has the same signed coefficient multiplying these
two coordinates. The [pulse-relaxation experiments of Kang et al.](https://www.osti.gov/servlets/purl/1838039)
use the latter coordinate in diffusion-limited samples. Here it is a
testable voltage restriction on full-cell data. Independent branch
intercepts allow a constant offset between the loaded and resting
measurements. The test isolates the contribution of the current pulse;
it cannot remove time-dependent voltage from prior pulses, charge-transfer
processes, finite diffusion lengths or both electrodes.

## Sample membership and timing

Reopen the [complete five electrical traces](../gitt-recovery-v1/reference.md)
and the [active-pulse roles](../gitt-pulse-v1/reference.md). An active run
has recorded current magnitude at least 0.5 A. Use the ensuing
nonactive run up to the next active sample or the end of the trace.
Use the closed active window from 10 to 30 seconds after the first active
sample. Pair it with the closed 10–30 and 10–60 second windows after the
first nonactive sample. Windows need full coverage and at least three
points. No point is moved between windows when fitting the clock model.

For pulses with a preceding nonactive sample, admit all onset times
(a) from that sample to the first active sample and all interruption
times (b) from the last active sample to the first nonactive sample.
Every eligible role has positive observed active duration, so the legal
box satisfies (a<b). This rectangular sample-gap rule allows unknown
timing for both edges. Missing windows and missing onset brackets retain
separate statuses. The current check records whether the active window
and the whole core hold within 0.005 A of −1 A, and whether the rest
window holds within 0.005 A of zero. These are stated thresholds on
reported data.

## An unknown intercept becomes pairwise inequalities

For slope (m) and signed coefficient coordinates (X_i) ordered by
increasing (X_i), a branch has an offset whose residual is at most
(epsilon) on every sample exactly when the intervals
([V_i-mX_i-epsilon,V_i-mX_i+epsilon]) intersect. Equivalently the
spread of the centered voltages is at most (2epsilon). Every ordered
pair therefore gives

```
(V_j - V_i - 2 epsilon) / (X_j - X_i)
    <= m <=
(V_j - V_i + 2 epsilon) / (X_j - X_i).
```

Active samples are ordered chronologically and relaxation samples in
reverse. Write (d_s=sqrt{t_{mathrm{late}}-s}-sqrt{t_{mathrm{early}}-s}).
For later versus earlier sample times, (d_s>0) and increases in
(s), since its derivative is the difference of the two reciprocal
square roots divided by two. The result extends to an endpoint with
a vanishing square root by continuity. The active difference is
(d_a). The reversed relaxation difference is (d_b-d_a>0).
Thus active extremes lie at the two onset bounds. Relaxation extremes
lie at the latest-onset/earliest-interruption and earliest-onset/latest-
interruption corners. Taking both extremes of the signed ratios bounds
the slope requirements over the **whole** legal timing box.

The strip intersection uses exact rational endpoints derived from
outward dyadic enclosures of these coordinate differences. The minimum
of each lower requirement and maximum of each upper requirement give
an outer interval for any admissible fit. The opposite choices give an
inner interval whose slopes work for all timing pairs, with the
intercepts allowed to vary by timing. An empty outer intersection
excludes a shared slope at every legal timing. A nonempty inner
intersection supplies a shared slope for every timing. The midpoint
can supply an additional legal witness. The remaining cases stay
unresolved by these bounds. A shared-slope exclusion is called a
slope mismatch only when both branches separately have witnesses at
the same midpoint and budget.

The independent audit checks each outer endpoint against its cited
pair using rationalized root differences. It checks witness slopes by
enclosing the full spread of centered voltages at the timing extrema or
at the midpoint, as appropriate. Every pair difference varies
monotonically between the specified extrema. These certificates attach
to the literal voltages and authored residual budgets. They supply
neither error bars from instrument metrology nor a diffusion
coefficient.
