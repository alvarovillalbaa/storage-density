# Continuous T/P sensitivity of the oxygen reference discrepancy

The original oxygen intake compares26 published reduced means with a restricted
PR infinite-dilution kernel;only rows25/26 are in its500..600K,12.5MPa domain.
The earlier four instrument corners are evaluations,not continuous extrema.
This successor holds all source means,parameters and interaction cards fixed
and encloses every point in the nominal T±2K,P±68000Pa rectangles.
Those rectangles use source-listed maximum instrument errors as a sensitivity
assumption. They do not establish joint measurement coverage or repair the
unknown original temperature scale,water pressure,fugacity reduction or raw data.
The source's estimated5.8% experimental error remains metadata only.

## Pure-water root certificate

Use exact declared decimal constants of the frozen PR parameter card. For each
species `a=ac*[1+kappa*(1-sqrt(T/Tc))]^2`,
`ac=0.45724*R^2*Tc^2/pc`, `b=0.07780*R*Tc/pc` and the original kappa polynomial.
No physically measured interval is attached to those constants.

Write `w=v/b_water>1`, `Q=RT/b_water`, `Astar=a_water/(RT*b_water)` and
`D(w)=w^2+2w-1`. The EOS becomes
`p(T,w)=Q*[1/(w-1)-Astar/D(w)]`.
On these subcritical water boxes kappa and the alpha factor are positive,so
`a_water'(T)<0` and `p_T>0`. The sign of `-p_w` is the sign of

`M(T,w)=D(w)^2-Astar*(2w+2)*(w-1)^2`.

A positive outward lower bound on each of64 fixed subintervals from1 through
the chosen upper support proves negative pressure slope on the whole physical
interval. M extends continuously to1 even though p has a pole there.
Since p tends to positive infinity at w→1+,a strict upper-bracket pressure below
the smallest admitted P gives exactly one root in that support. It is the
smallest physical-volume root and is mechanically stable;this is not a global
mixture stability theorem.

Temperature monotonicity and the negative volume slope imply that the root
increases with T and decreases with P. Bisection at T_low/P_high and
T_high/P_low supplies universal lower/upper roots for a full cell. Strict
pressure signs at those two bracket endpoints are checked outward. A fixed
search grid and iteration budgets refuse unsupported cases rather than
silently changing branches or resolution.

## Henry enclosure

At infinite oxygen dilution the parent relation is `K=P*exp(ln_phi_O2)` on
the dense pure-water branch. Algebraically cancel P inside its repulsive log
before interval evaluation. For beta=b_oxygen/b_water and s=sqrt(2):

`ln(K/1Pa)=ln((Q/(w-1))/1Pa)+beta*(P*w/Q-1)`
` - Astar/(2*s)*[2*(1-k_oxygen,water)*sqrt(a_oxygen/a_water)-beta]`
` * ln[(w+1+s)/(w+1-s)]`.

The pressure unit reference is explicit;no logarithm of an unspecified
dimensioned quantity is asserted. Each16×16 closed T/P partition covers its
rectangle,with shared boundary edges and no interior gaps. Outward interval
evaluation on the universal root bracket supplies a continuous K enclosure
for each cell. The minimum lower/maximum upper across all256 cells encloses
the entire model-box range. It need not locate true extrema or be tight.

There are six distinct model boxes,not six observations:two exposed means and
three already authored O2-water k values. The seven original interaction cards
per mean are retained as14 linked views;five cards share the same inactive-pair
oxygen result. Their aliases do not increase a scientific sample denominator.
The unchanged20% screen is descriptive. An interval overlapping its boundary
stays indeterminate;no numerical-width claim clears that overlap.

## Audit and limits

The primary uses directed Decimal80 operations. Monotone elementary-function
endpoints use correctly-rounded nearest sqrt/log/exp and their adjacent Decimal
values. This trusts those standard-library semantics and the written PR
derivation;it is not a formal proof-assistant certificate.

A separate Decimal100 implementation recomputes parameter and root-bracket
signs and bounds M using exact Fraction endpoint algebra. It checks the
molar-volume form as a separate expression,then reconstructs the tighter
scaled-volume interval with independent arithmetic. A third,unchanged parent
PR kernel evaluates four corners and a center per cell using its cubic-Z roots.
Those point checks catch implementation differences but do not replace the
coverage/monotonicity argument. The audit shares the selected data and physical
model;no independent source family or laboratory validation is supplied.

The comparison target remains a published modified-Henry reduced mean using
estimated vapor composition and generalized-chart fugacity. Our infinite-dilution
PR reference is not a reconstruction of that quantity at finite composition.
A discrepancy persistent over these assumed T/P rectangles therefore rules out
only this instrument-coordinate sensitivity as a reconciliation of these fixed
numerical references. It does not identify physical model error,its cause or a
recommended parameter correction. Original phase,Henry,inverse-processing and
NASA-voltage negative results remain unchanged. No reaction,hydrogen,device,
installed storage capacity or operating authority is added.
