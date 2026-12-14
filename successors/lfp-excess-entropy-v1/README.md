# Composition-dependent excess entropy for LiₓFePO₄

Keep the two free-energy branches and the coexistence envelope at 260 °C
from the [frozen transfer study](../../docs/results/2026/12-03/lfp-temperature-transfer-findings.md).
Add the term `(T−T₀)(a x²/2 + b x³/6)/T₀` to the normalized free energy
`g/(RT₀)`. The slope of warming in the curvature numerator becomes
`W(x) = 1 + x(1−x)(a + b x)`. The correction is a candidate excess
entropy function. It contributes zero to the anchor free energy.

A positive `W` on the entire composition domain makes the free-energy
increment strictly convex for `T > T₀`. Every composition that supported
the anchor graph then remains supporting. Each warm gap stays inside its
anchor gap and closes when its last negative curvature disappears. The
closure occurs at the maximum of `T₀(B−1)/W` over the anchor gap, where
`B = −x(1−x) P''` for the frozen reference polynomial `P`.

Test the entire quadratic correction family (`b=0`). A fixed Li-poor
composition and the upper drawn closure temperature imply a lower bound
on `a`. Show whether that bound would already close the entire Li-rich
gap at the lower drawn temperature. The same proof applies to `b≥0`
when all Li-rich compositions are above the witness composition.

Construct one cubic correction for each branch. On a fixed mesh in each
gap, find the least intercept `a` that yields nonnegative curvature at the
target temperature for each trial slope `b`. Use bisection to equalize
the two mesh intercepts and round the resulting coefficients to the
registered grid. The mesh only chooses coefficients. Exact interval
proofs verify global positivity of `W`, enclose every closure candidate
over the continuous composition intervals and compare composition with
the separately read apex bands. The drawn temperatures are fitting
targets. The drawn compositions provide a check on the shape of the same
diagram. [Dodd, Yazami and Fultz, Figure 6](https://authors.library.caltech.edu/records/366zs-pk669)
