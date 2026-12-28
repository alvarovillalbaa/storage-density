# Bounded rational audit of the relaxed composition witnesses

This audit uses the exact profiles and final classifications of the
[relaxed-witness study](../relaxed-composition-witness-v1/README.md).
The original auditor accumulates unrounded rational logarithm terms
with different denominators. Here each logarithm interval is rounded
outward to a 36-place decimal grid before applying the same independent
energy formulas. This contains the original interval and bounds the
cost of summing rational terms across profiles. Exact coordinates,
inventory and derivative integral use their original rational values.

The original search, profiles, thresholds and grid are pinned. The
replay action reruns the original generator and compares the complete
output byte for byte. The audit action reconstructs all ten energies and
thirty complement and periodic forms using the modified enclosures and
checks the four grid verdicts. The additional outward rounding is an
audit change applied to previously captured data.
