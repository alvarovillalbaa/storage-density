# Quantifying the missing unrestricted minimum

Keep the [reflection theorem](../reflection-minimum-v1/reference.md),
[finite spatial scales](../finite-scale-v1/reference.md) and the unchanged
mean-half functional on H1([0,1]):

    E_b[u]=integral[V_w(u)+b*u_s^2/(2*pi^2)],
    V_w(u)=f_w(1/2+u)-f_w(1/2), integral u=0, |u|<=1/2.

This reference subtracts the uniform energy, so E_b[0]=0. Restoring its
constant does not change any energy difference. Write M(b)=min E_b over
the entire admissible class and C(b)=min E_b over its antisymmetric class.
The accepted fundamental pair attains C(b) for 0<b<2(w-2). A global minimum
exists by the direct method: the bounded continuous potential and positive
gradient term bound H1; compactness, the closed mass/range constraints and
weak lower semicontinuity retain a minimizer. No kinetic assertion follows.

## The exact worst reflection deficit is a different minimization problem

Put v(s)=[u(s)+u(1-s)]/2 and z(s)=[u(s)-u(1-s)]/2. Both are admissible
mean-zero fields, and their gradients are orthogonal. The absolutely uniformly
convergent entropy series on [-1/2,1/2] has the form

    V_w(t)=-(w-2)t^2+sum_(n>=2) 4^n*t^(2n)/[2n(2n-1)].

Pairing points s and 1-s shows that every mixed even monomial is nonnegative.
Keeping all pure v and z terms gives the all-field splitting inequality

    E_b[u] >= E_b[z]+E_b[v].

This is stronger information than simply testing stationary fields, but it
does not prove that E_b[v]>=0 below the old gate. Since v is reflection-even,
let h(t)=v(t/2), 0<=t<=1. Its mean is zero because each half of v has zero
integral. Changing variable gives the exact identity

    E_b[v]=E_(4b)[h].

Conversely any admissible h extends to a reflection-even v by this rescaling
and reflection. The extension belongs to H1 even without prescribed endpoint
derivatives; its midpoint traces coincide. Therefore

    D(w,b):=sup_u [E_b[z]-E_b[u]] = -M(4b).

The upper inequality follows from splitting and E_b[v]>=M(4b); equality is
attained by taking z=0 and reflecting a minimizer at 4b. This identifies the
sharp variational deficit exactly. It does not numerically compute M(4b).
For all 67 retained source intervals the old global theorem identifies that
scaled minimum: uniform when 4b>=2(w-2), otherwise the reflected fundamentals
in its certified band. This proves what the projection can miss, rather than
showing that the original fundamental misses the actual global minimum.

For every admissible u, E_b[z]>=C(b), so

    0 <= C(b)-M(b) <= D(w,b).

The left side can still be zero when the right side is strictly positive.
Neither a counterexample to energy-decreasing projection nor a positive upper
bound refutes global minimality of the original fundamental.

## An explicit uniform upper from an effective bulk well

Reflection-even mean-zero Poincare gives integral v_s^2>=4*pi^2*integral v^2.
Together with the same mixed-term inequality,

    E_b[u]-E_b[z] >= integral V_(w-2b)(v).

Define U(lambda)=-min_|t|<=1/2 V_lambda(t), with U=0 for lambda<=2.
It is monotone increasing in lambda. For lambda>2 the two minimizers are
the bulk binodal amplitudes +/-a, where atanh(2a)/a=lambda. Consequently

    D(w,b)<=U(w-2b)<=3*max(w-2-2b,0)^2/16.

The final bound minimizes -delta*t^2+(4/3)t^4 over t; dropping the remaining
positive entropy terms only lowers this potential. The logarithmic bulk depth
is tighter. For an accepted interval [blo,bhi], evaluating U at w-2blo bounds
every real stiffness in the enclosure. The exact branch stiffness remains
the original integral-defined value, rather than an interval midpoint.

For any global minimizer, or any u with E_b[u]<=C(b), the older quartic
projection inequality and Jensen also give, for N=integral v^2,

    0 >= -(w-2-2b)*N+(4/3)*N^2,
    N <=3*max(w-2-2b,0)/4.

This is a squared L2 bound on the even composition component. It is not a
pointwise concentration tolerance or a proof that the component is nonzero.
At or above the old gate it vanishes, retaining the inherited global theorem.

## A fixed admissible witness makes the deficit positive

Let delta_lo=max(w-2-2bhi,0), q=delta_lo/2 and
v(s)=sqrt(q)*cos(2*pi*s). All positive jobs have 0<q<1/4, so the witness
is admissible, mean zero, reflection-even and smooth. Its projection is zero.
The full interval of its energy is computed from

    E_b[v]=(b-w/2)*q+H(q),
    H(q)=sum_(n>=1) binom(2n,n)*q^n/[2n(2n-1)]
        =log((1+sqrt(1-4q))/2)+1-sqrt(1-4q).

If the upper energy at bhi is negative, minus that upper is a strictly
positive lower for D(w,b) over the entire source interval. This witness
compares projection with a pure even field; it is not a lower-energy
competitor to the original fundamental. Zero-depth limits and no-orbit cards
do not receive invented finite branches.

## Arithmetic and sources

The primary locates effective-well roots by 128 positive atanh-series terms
and 96 exact bisections. Powers round outward at 160 bits; the remainder after
N terms is at most 2*r^N/[(2N+1)(1-r)], r=4a^2. The potential series and cosine
series also have explicit positive geometric tails. Final depths and cosine
energies round outward to 80-bit dyadic intervals.

The secondary uses the accepted 192-bit range-reduced integer log primitive
to locate the same root decisions. At the midpoint m of a root bracket of
width h, the stationary-root Taylor bound has error at most K*h^2/8, with
K=4/(1-4*a_hi^2)+2*lambda bounding |V''|. This reconstructs the minimum without
the primary potential series. Closed log/square-root cosine entropy replaces
the primary central-binomial expansion. Both independent high-precision
constructions must round to the same report intervals; failure is retained,
not repaired by widening a frozen tolerance.

The old period quadrature, class-minimum theorem, source records, Fraction,
I/O, bisection schedule and written variational argument remain shared premises.
The separate code imports no new primary kernel or study. There is no formal
proof assistant or independent human proof review. The model context was
rechecked in [Burch and Bazant (2009)](https://arxiv.org/html/0906.3869v1),
which distinguishes closed Cahn-Hilliard boundaries from surface reactions.
The inequalities here are local derivations; that paper is not cited as a
proof of this global-minimum result. No new empirical source body was acquired.

No physical gradient length, material temperature, mobility, kinetic stability,
voltage, Wh/kg or battery/pack gain is inferred. All earlier global labels,
15 below-gate grid roles, 56 off-half intervals, failures and first outcomes
remain untouched. A quantitative unresolved energy corridor is not physical
validation, native admission, hardware authority or recovered-laptop merging.
