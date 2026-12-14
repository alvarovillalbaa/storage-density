# Bounds on off-center coexistence

Use the [inherited gradient functional](../gradient-thresholds-v1/reference.md). The excess above the constant field at fixed mean m is

    E_b[c] − E_b[m] = integral [f(c) − f(m)] + b/(2 pi²) integral (c')²
    f(c) = c log c + (1−c) log(1−c) + w c(1−c)

The domain is the unit interval with 0 ≤ c ≤ 1, c in H1, and integral c = m. The endpoints are free. The transition b* is the positive supremum of the ratio of bulk saving to the unit-stiffness gradient cost. At coexistence the constant field and a reflected pair already tie by the [inherited theorem](../off-half-coexistence-v1/reference.md). This successor confines the location of that tie. Complementing c maps the problem at m to the problem at 1−m with identical energy. The gradient model has its origin in the square-gradient free energy of a nonuniform composition. [Cahn and Hilliard, 1958](https://doi.org/10.1063/1.1744102)

## Upper bound over all profiles

Take m < 1/2, and let k = 2 log((1−m)/m)/(1−2m), H = 2w−k, and d = 1/[m(1−m)]−k. The binary entropy tangent residual D(c||m) is at least k(c−m)²/2 over the closed composition interval. On c ≤ m, the second derivative of the entropy is 1/[c(1−c)] ≥ 1/[m(1−m)], so that side has the extra lower bound d(c−m)²/2. The endpoints follow by continuity. The quadratic interaction adds −w(c−m)² to the tangent residual and the linear term integrates to zero. [Inherited entropy support](../off-half-support-v1/reference.md) · [Weissman et al., Theorem 2.2 and Proposition 4.2](https://shiftleft.com/mirrors/www.hpl.hp.com/techreports/2003/HPL-2003-97R1.pdf)

Let u = c−m, decompose u = v+r into its first Neumann cosine mode v and the remaining modes r, and put V = ||u||². There is no constant mode. For V>0 write x = ||u_-||/sqrt(V) and y = ||r||/sqrt(V), where negative part means max(−u,0). The higher modes have spectral values at least 4 pi², so the gradient integral divided by pi² is at least V+3||r||². The negative-part map is a contraction in L2 and the first cosine has half its squared norm on each sign. Therefore

    x+y ≥ sqrt((1−y²)/2)
    2(x+y)²+y² ≥ 1
    2(E_b[c]−E_b[m])/V ≥ b−H + d x² + 3b y².

With s ≥ max(H−b,0), a sufficient condition for strict positivity on every nonconstant field is that the quadratic form

    (d−2s) x² − 4s x y + 3(b−s) y²

is positive definite. Its first diagonal and Schur complement give rational checks; x and y cannot both vanish. Bound k on both sides to choose s from an upper bound on H and d from a lower bound on the curvature gap. For d>0 and H>0 the form is positive definite at b=H with exact coefficients, so it is still positive at some strictly smaller positive stiffness. With conservative rational entropy bounds fixed, the tested form is monotone in b for 0 ≤ b ≤ the upper bound on H. The diagonals increase and the magnitude of the off-diagonal decreases wherever the diagonals are positive. Above that upper bound, s=0 suffices. Positive definiteness gives a strict energy margin proportional to V and certifies upper endpoints throughout the full H1 domain. It even allows a sufficiently small decrease in the tested b by continuity.

## Lower bound from an exact finite field

An increasing coordinate mesh with rational nodal compositions defines an admissible piecewise-linear field after checking its exact trapezoidal mass and its closed composition range. Each segment contributes (right composition − left composition)² / segment width to the derivative integral J. Its bulk contribution is the width times the endpoint value for a plateau, or the width times the divided difference of an antiderivative for a ramp. The antiderivative uses the exact primitive of t log t, namely t² log(t)/2−t²/4, taking the continuous limit at zero. The interaction integrates as a polynomial.

For D = integral f(c) − f(m) < 0, the witness beats uniform at every nonnegative b strictly below −2 pi² D / J. Directed intervals for logarithms and pi supply a strict rational endpoint. The auditor computes segment mean entropy directly and integrates the quadratic interaction separately, with different argument reduction for logarithms and a separate arctangent identity for pi. Reflection preserves the mass relation, gradient and excess and is checked explicitly on the second composition of each pair. A witness proves existence below its endpoint. Its shape need not be stationary.

The proposal search initializes from two independently varied endpoint compositions and an analytic plateau-ramp width. It improves the nodal values while preserving weighted mean, then projects the rounded values back to exact mass. The resulting profiles were exposed before the rational freeze. Neither proposal optimality nor field-level uniqueness of a nonuniform minimizer follows. The final bounds intersect the certified bounds with both inherited intervals. Grid comparisons use strict inequalities, leaving equality and overlap in the unresolved class. The conclusions concern static energy in the model and do not supply an empirical material calibration or a kinetic stability certificate.
