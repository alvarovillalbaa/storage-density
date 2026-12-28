# Retiming the Hakadi windows under shared clock error

The [fixed-pair study](../hakadi-charge-2c-shared-clock-v1.0.1/README.md)
finds a third-quarter current violation at a common shift of 15.7472 ms.
This study asks how far the radius can grow when the nominal starts may
move anywhere within the same two archived recharges. It retains the
83 two-cell strings, both cap endpoints, 149 mAh opening allowance, full
1 W reserve and the two 10 s windows. The independent case is inherited.
The search uses a 0.01 ms radius grid for 25%, 50%, 75% and 100% shared
error. The selected nominal starts may differ by case.

The inherited nominal current/power cover is a necessary screen since
zero shift is feasible. Erode the voltage-safe start intervals by the
marginal radius in each trace and intersect them with the cover. For
each remaining rectangle of starts, test timing shifts at the strip
vertices and at zero. At each shift, exact quarter-current ranges bound
the smallest possible mismatch on that rectangle. Monotone charge bounds
over the same starts give an optimistic common correction interval. The
sum of the upper Bernstein power bounds is a necessary power condition
at each shift. Any violated necessary condition excludes the rectangle.

Try the midpoint of each surviving rectangle and bisect its longer axis
if needed. Prefer the largest remaining rectangle by its longest side.
At a candidate pair evaluate all timing shifts for current
and opening charge using the predecessor's exact quadratic extrema.
Sum the individual lower Bernstein bounds to certify terminal power.
The eroded intervals certify voltage, and the witness records the peak
at the attained radius. Feed a candidate's violating timing shifts back
into the rectangle tests to cover interior timing failures. The
partition can leave unresolved boxes at the smallest allowed width or
the subdivision budget.
An exhausted partition excludes all starts at that radius. The previous
independent residual exclusion also applies once the residual radius
reaches the earlier excluded value.

Track the attaining and excluded endpoints independently when a
probe is unresolved. The pure common timing search ends at 128 ms or
an earlier certified exclusion. The audit reconstructs literal input
integrals, current extrema and the cover with the inherited independent
geometry and overlap routines. Results remain conditional on the two
archived specimens, source uncertainty and the modeled comparison.

## Deviation from the first partition

The [first version](../hakadi-charge-2c-retimed-clock-v1/freeze.json)
orders boxes by the most optimistic current gap and can keep splitting
a narrow box when a violating shift is interior to the timing set.
After more than eight minutes without a completed case, this successor
adds a lower bound on box width and uses exact violations from tried
centers as additional necessary conditions. It preserves the timing
grid, physical assumptions and first capture.
