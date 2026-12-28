# Water-only nonideality reference

IAPWS R7-97(2012), *Revised Release on the IAPWS Industrial Formulation 1997
for the Thermodynamic Properties of Water and Steam*, supplies this model.
The [official release](https://iapws.org/technical-guidance/release/IF97-Rev)
links the [PDF](https://iapws.org/public/documents/UWTF-/IF97-Rev.pdf), retained
as [raw source](sources/IF97-Rev.pdf). Its cover permits publication in whole
or part with attribution to the International Association for the Properties
of Water and Steam. This permission covers that source, not a new license for
the original code in this repository.

The reference constant is R=0.461526 kJ/(kg K) (Eq1, p5). Use it unchanged;
modern molar constants divided by the earlier producer's chosen molar mass
would define a different convention. The source reference sets saturated-liquid
internal energy and entropy to zero at the triple point (Eq8, p7). The ideal
coefficients in Table10, p13 are those for stable Region2, not the alternate
first two coefficients in its metastable Eq18 footnote.

With pi=p/(1 MPa), tau=540 K/T, gamma=g/(RT):

```
gamma_ideal = ln(pi) + sum(n_i * tau**J_i)                 # Table10, 9 terms
gamma_residual = sum(n_i * pi**I_i * (tau-0.5)**J_i)       # Table11, 43 terms
g = R*T*gamma
h = R*T*tau*gamma_tau
s = R*(tau*gamma_tau-gamma)
v = R*T*pi*gamma_pi/(1000*p_MPa)
u = h - 1000*p_MPa*v
cp = -R*tau**2*gamma_tautau
Z = pi*gamma_pi
```

Total cv and speed of sound follow Table12, p15; derivatives follow Tables13–14,
p16. Residual quantities subtract the ideal part of this same formulation.
They are not differences between IF97 and the earlier NIST Shomate fit.
The source's mass-specific reference values are not chemical formation values.
No reaction work or voltage may be computed by adding these absolute h/g values
to the earlier molar producer. Such reuse needs a separately versioned reference
alignment, R/mass convention and H2/O2 treatment.

The published Region2 range (p17) uses Eq30 saturation pressure below623.15K,
Eq5 B23 pressure up to863.15K and100MPa above. Eq30 coefficients are Table34,
p34, with its formula on p33; B23 coefficients are Table1, p6. The implementation
starts at273.16K to exclude the source's273.15–273.16K metastability caveat.
It also refuses pressures within1e-50MPa of a computed saturation/B23 boundary
to avoid unsupported equality decisions at finite arithmetic precision. It
does not return a saturated vapor quality or liquid/twophase state.

Table15, p17 supplies three public program-verification states with v,h,u,s,cp,w;
Table35, p34 supplies three saturation-pressure points, and p6 supplies one B23
point. The [benchmark card](benchmarks.json) transcribes their displayed centers
and half-last-place rounding intervals. Passing those intervals checks software
reproduction of the source equation, not experimental accuracy. Reused public
checks and the nine old-grid state conditions are not independent new evidence.

Root inspected both extracted PDF text and locally rendered pages5,6,7,13,14,15,
17,33,34 before registering outcomes. Browser screenshot requests returned
citations without image pixels; the local render was used for the visual audit.
No metastable supplemental coefficients, backward property inversions or other
IF97 regions were transcribed. Source/card pins and audit limits are in
[source-contract.json](source-contract.json).
