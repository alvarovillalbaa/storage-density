# Quartic coexistence requires moving a Figure 6 contact by more than 0.02

The single-branch quartic model with ideal site entropy cannot
reproduce both LiₓFePO₄ coexistence gaps at 260 °C anywhere within
**±0.02 Li fraction** of the four registered contacts. Its minimum
common-tangent residual over that entire box is about **0.01252624**
in the coefficient of `x²` in `g/(RT)`. The smaller ±0.01 box is
also excluded. [First study and graphical inputs](lfp-gap-topology-findings.md)
· [Dodd, Yazami and Fultz, Figure 6](https://authors.library.caltech.edu/records/366zs-pk669)

The smallest radius that admits a quartic common tangent to each
pair is strictly between **0.02098875981 and 0.02098875988**. The first
solution shifts all four nominal contacts down by the same radius,
to approximately **0.09901124, 0.53901124, 0.63901124 and 0.82901124**.
Both chords are on the global convex envelope. The homogeneous
branch between them is strictly convex, and each open gap has
higher homogeneous energy than its chord.
[Derivation](../../../../successors/lfp-quartic-tolerance-v1/README.md)

The proof checks positive partial derivatives in three coordinates
over the largest four-dimensional box, covering it with 80 regions.
Two regions on the lower faces prove that the residual also increases
with the remaining coordinate there. This reduces the minimum at each
radius to a single corner. A 24-step rational bisection encloses the
zero there, and six signed curvature bounds establish the two global
gaps. The earlier unresolved search is preserved.

The threshold exceeds the wider registered reading tolerance by
about **0.00099** in Li fraction. This quantifies sensitivity to the
chosen points on a proposed phase diagram. The result remains
conditional on the single ideal-entropy branch and the retained
nominal contacts. Source metrology and transfer to other temperatures
and particle sizes remain open.

The independent Decimal-log audit checked all 82 derivative regions,
the root signs and the global-envelope curvature. The exact outcome
replayed byte for byte with Python 3.11 in a network-denied Gitless
export. Python 3.12 ran the audit. Native checks replayed 824 cases
and validated 31 FND-01 envelopes.
[Exact outcome](../../../../successors/lfp-quartic-tolerance-v1/results/study.json)
· [Verification](lfp-quartic-tolerance-verification.json)
