# Conditional inverse processing of oxygen means

The method on printed pages 4–5 (PDF pages 12–13) of
[Cramer 1982, RI8706](https://stacks.cdc.gov/view/cdc/201794), retained in the
[source copy](../oxygen-observation-v1/sources/Cramer1982-RI8706.pdf), uses

```
k = phi * (P - w) / x
```

Here P is total reactor pressure, w is the water vapor pressure used in the
reduction, x is dissolved oxygen mole fraction and phi is the pure-oxygen
fugacity coefficient evaluated at total P. The source estimated vapor
composition from pressure rather than measuring it. Its water pressure came
from Keenan–Keyes and its fugacity from a generalized chart. Individual values
and raw repeated extractions are unavailable in the retained source table.
The source means are reduced experimental summaries, not exact x measurements.

## Exact serialized benchmark and inherited composition boxes

The [finite oxygen stage](../oxygen-vle-v1/reference.md) replaced those missing
inputs with PR pure-gas fugacity and IAPWS saturation. The
[localization stage](../binary-composition-v1/reference.md) subsequently enclosed
the unique model liquid fraction x in [l,h] for each fixed nominal T,P and
interaction card. It established those phase pairs only in its specified
bulk/ensemble/model domain. Its theorem and numerical kernel remain trusted
upstream assumptions; this new algebra does not rerun that proof.

Let kp and xp be the serialized parent apparent-Henry proxy and candidate
liquid fraction. Let y0 be the serialized parent estimated vapor oxygen
fraction. Define exact rational benchmark scalars from these strings:

```
N0 = kp*xp
phi0 = N0/(P*y0)
w0 = P*(1-y0)
```

Then K0(x)=N0/x. This definition freezes numerical parent processing factors,
including their serialization error. It does not assert that phi0 is the exact
PR value, that w0 is exact IAPWS saturation, or that either is the original
experimental input. The parent scalar approximation uncertainty is not turned
into a physical bound. All results below are conditional on this exact
serialized benchmark and on the inherited composition enclosure.

## Inverting one factor at a time

For the nominal reported mean km, changing only water pressure requires

```
w_required(x) = P - km*x/phi0
```

It decreases with positive x, so its exact enclosure is
`[P-km*h/phi0, P-km*l/phi0]`. The admissible algebraic range is
`0<=w<P`; this permissive range is a necessary condition, not a claim that
every such water pressure is physically possible at the fixed temperature.
If even the upper endpoint is negative, no nonnegative water pressure can
reconcile the nominal mean anywhere in the composition box while phi0 stays
fixed. If its lower endpoint is nonnegative, every enclosed x has an
algebraically admissible water pressure. Otherwise the true model composition
is not localized well enough to decide which side of zero it occupies.

Equivalently, the maximum apparent k permitted by nonnegative w is phi0*P/x.
Changing only fugacity at frozen w0 requires
`phi_required(x)=km*x/(P-w0)` and multiplier `r(x)=km*x/N0`.
Its smallest possible fugacity when w can vary over [0,P) is `km*x/P`;
the corresponding multiplier relative to phi0 is `km*x*y0/N0`.
These are required input changes, not recommended corrections or estimates
of an experimental error. Source pressure and temperature are held nominal.

## Joint factor tradeoff and exact domain tests

For any positive fugacity multiplier r, the compatible water-pressure curve is
`w_required(r,x)=P-km*x/(r*phi0)`. Its band uses x=h for the lower endpoint
and x=l for the upper. The same zero-domain test applies at every registered
r. Increasing r increases required w; no discretized curve is used to infer
what happens between the five views. The explicit formula describes every r>0.

The audit uses independent exact Fraction arithmetic and cross-multiplied
identities, for example `r*phi0*(P-w_lower)=km*h`. No rounded decimal enters
these tests. Domains and ordered bounds are checked separately. Its numerical
independence concerns this algebra; it shares source selection, the inherited
phase proof and the physical reduction assumption. It is not a formal checker.

## Source review and applicability

The two fixed source conditions remain nominal 513.85 K/6.7 MPa and
561.15 K/12.3 MPa, with three already exposed authored interaction cards.
The report's estimated 5.8% error is not an absolute pointwise bound or a
confidence interval here. Printed rounding, instrument errors, unknown
correlations, temperature scale and fit-family overlap are not resolved.
No source row, nominal condition, composition radius or parameter is adjusted
after seeing an inverse result.

The original research by [Bok, Moog and Brendler (2023)](https://www.frontiersin.org/journals/nuclear-engineering/articles/10.3389/fnuen.2023.1158109/full),
sections 3 and 4.5, limits its pure-water fit to 273.15–373.15 K and states
that higher-temperature observations were excluded. Its corrected
[tables](https://www.frontiersin.org/journals/nuclear-engineering/articles/10.3389/fnuen.2023.1292254/full)
were also checked. We therefore do not import it as a valid reference at these
two nominal states. A later publication date does not establish matching scope.
This review acquires no new measurement or untouched validation family.

Neither an impossible water-only adjustment nor a large required fugacity
factor identifies the physical source of disagreement. Joint source-processing,
model-form and measurement errors remain possible. Independent raw mixture
measurements and original reduction inputs are still needed for calibration or
physical accuracy. No reaction, hydrogen, hardware or storage-capacity claim
is added to any producer or propulsion consumer.
