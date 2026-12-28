# Fixed-mean entropy support in the closed gradient model

The unchanged [finite-gradient functional](../finite-gradient-v1/reference.md)
has f(c)=c ln c+(1-c)ln(1-c)+w c(1-c) and gradient coefficient b/(2 pi²)
on the unit interval, with prescribed mean m and free endpoint composition.
Let c belong to H1, 0<=c<=1 and 0<m<1. All quantities are dimensionless.
The linear entropy tangent integrates to zero at fixed inventory, so

    E[c]-E[m] = integral[D_B(c||m)-w(c-m)²+b/(2 pi²)c_s²]ds.

We use a known sharp Bernoulli relative-entropy inequality. The inspected
primary technical report by Weissman, Ordentlich, Seroussi, Verdu and Weinberger,
[HPL-2003-97(R.1)](https://shiftleft.com/mirrors/www.hpl.hp.com/techreports/2003/HPL-2003-97R1.pdf),
defines natural-log divergence and phi in Eqs3-4; Theorem2.2 and Proposition4.2
give the bound and sharpness. Its L1 distance for Bernoulli parameters is
2|c-m|; accounting for that factor gives the support below. This is existing
mathematics applied to the declared model, not a new physical discovery.
Only remote PDF text/pages were inspected; raw source bytes were not archived.

Put kappa(m)=2 ln((1-m)/m)/(1-2m), with center value 4. Then

    D_B(c||m) >= kappa(m)/2 * (c-m)².

The pointwise constant is sharp: for m!=1/2 equality also holds at c=1-m.
Here is a self-contained calculus argument for the full interval, rather than
an inference from sampled probes. By reflection assume m<1/2 and define
H(c)=D_B(c||m)-kappa(m)(c-m)²/2. Direct identities give H(m)=H(1-m)=0 and
H'(m)=H'(1/2)=H'(1-m)=0. With z=1-2m, kappa=4 atanh(z)/z lies strictly
between 4 and 1/[m(1-m)]: compare the positive series coefficients of atanh(z)/z
and 1/(1-z²). H''(c)=1/[c(1-c)]-kappa therefore has exactly two symmetric
zeros alpha and 1-alpha with m<alpha<1/2. H' increases, decreases, then
increases, with zeros m,1/2,1-m. Consequently H decreases to zero at m,
increases to its central maximum, decreases to zero at 1-m, then increases.
It is nonnegative everywhere, strictly positive away from those two points.
The center case follows from entropy curvature >=4, strict off the center.
Endpoint compositions follow by continuity with 0ln0=0.

For u=c-m with zero mean, Neumann Poincare gives integral c_s²>=pi² integral u².
Combining the two inequalities yields

    E[c]-E[m] >= (b+kappa(m)-2w)/2 * integral(c-m)².

If the coefficient is nonnegative, uniform composition is the unique global
minimum, including coefficient equality. Strictness at equality follows since
an H1 field in one dimension has a continuous representative: a nonconstant
field cannot take only the two pointwise equality values. It must spend positive
measure in the strict support region. At mean1/2 this recovers the parent's
certificate, including its marginal center cases. This is an all-field proof
under the stated model, not sampled-profile optimality or a formal proof system.

Kappa is symmetric about1/2, strictly decreasing on(0,1/2), tends to infinity
at zero and to4 at the center. The positive atanh series proves monotonicity.
For v=2w-b>4 there is one lower-mean root kappa(m_G)=v. The outer regions
m<=m_G and m>=1-m_G satisfy the sufficient global certificate. They are not
exact phase boundaries: failure of this sufficient inequality says nothing
about existence or energy of another phase. The parent's local spinodal uses
1/[m(1-m)]=v. Since kappa(m)<1/[m(1-m)] away from the center, the sufficient
global boundary precedes the local-spinodal boundary. The intervening region
must not be labelled metastable without an actual lower-energy competitor.

The primary encloses logarithms with32 positive atanh terms after normalization
by powers of2. The audit uses powers of4 and96 recurrent terms. Both bound the
positive tail geometrically using the first omitted denominator. The primary
bisects each boundary64 times; the auditor checks endpoint signs and width
directly, without importing that root finder. It verifies the original70profiles,
all1470states,21mean coefficients and483pointwise arithmetic probes, retaining
all old linear/global dispositions. Probes check implementations; the calculus
argument supplies the continuum inequality. Sharpness of the scalar support
does not mean the full gradient functional can attain every lower inequality.

This retrospective mathematical extension changes no source data, parent
coefficient, stationary solution, first outcome, physical calibration or native
pack model. Physical temperature, composition identification, surface/elastic
effects, mobility, dynamics, OCV and device/aircraft transfer remain unresolved.
