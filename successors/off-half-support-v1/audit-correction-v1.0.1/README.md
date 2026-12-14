# Reciprocal logarithm audit correction

The first v1 primary capture completed, but the first audit failed. At means
11/20 and3/5 its valid power-of-four log enclosures were wider than the primary
intervals. At11/20, widths were approximately4.94e-44 versus6.22e-66; overlap
was not enough for the promised containment check. No result was accepted by
that failed audit. The [first refusal](../results/first-failure-audit-capture.json),
frozen original code and [primary report](../results/study.json) remain unchanged.

This correction uses ln(x)=-ln(1/x) before power-of-four normalization for x<1.
It retains96 terms and the same positive-tail bound. This avoids subtracting
the relatively wide ln4 interval for values just below1. The complete structural
auditor is retained with that arithmetic change in a separately frozen version;
it imports neither primary math nor the primary root finder. New controls cover
both failed means and their reflected/near-one logarithms.

The [corrected audit](results/audit.json) checks the exact same primary report.
This is a verification correction after exposure, not a new dataset, independent
confirmation or changed scientific outcome. See [derivation](../reference.md)
and [combined findings](../../../docs/results/2026/11-19/off-half-support-findings.md).
The old v1 README's anticipated successful audit link remains historically
unfulfilled; this version supplies the accepted audit at its own path.
