# Quintic LiₓFePO₄ fits close to the Figure 6 reading bands

Two retuned quintic excess-entropy corrections quantify how closely
degree five can approach the original graphical constraints. One
preserves both closure bands and misses the upper 300 °C contact band
by at most **0.000225** in lithium fraction. The other preserves both
300 °C contact bands and exceeds the Li-poor closure temperature band
by at most **0.151 °C**. Each has strictly positive warming curvature
throughout the composition range.
[Figure 6](https://authors.library.caltech.edu/records/366zs-pk669) · [Frozen method](../../../../successors/lfp-entropy-quintic-margin-v1/README.md)

| Quantity | Fit preserving the closure bands | Fit preserving the contact bands | Original reading band |
| --- | ---: | ---: | ---: |
| Li-poor closure temperature, °C | 319.99899–319.99908 | 320.14999–320.15008 | 310–320 |
| Li-poor closure composition | 0.344249–0.344251 | 0.344249–0.344251 | 0.30–0.37 |
| Li-rich closure temperature, °C | 276.00099–276.00105 | 276.00199–276.00203 | 276–286 |
| Li-rich closure composition | 0.765499–0.765501 | 0.765529–0.765531 | 0.71–0.79 |
| Lower contact at 300 °C | 0.218350–0.218353 | 0.218049–0.218052 | 0.18–0.22 |
| Upper contact at 300 °C | 0.454775–0.454780 | 0.455017–0.455023 | 0.455–0.50 |
| Minimum warming curvature, fraction of ideal site rate | 0.00007681–0.00007682 | 0.00106334–0.00106335 | Positive (model assumption) |

Lowering the upper-contact floor by 0.00023 admits the first fit. That
change corresponds to roughly a tenth of a pixel at the scale of the
registered Figure 6 rendering. Raising the Li-poor closure temperature
ceiling by 0.151 °C admits the second. These are sensitivity probes for
two fixed laws. The minimum adjustment across the full quintic family
and compatibility of that family with all original bands remain open.
[Registered rendering and reading bands](../../../../successors/lfp-quartic-entropy-v1/protocol.json) · [Earlier degree-six witness](lfp-entropy-degree-six-findings.md)

At 300 °C and bulk lithium fraction 0.33, the new fits predict
100.03–100.05 and 100.35–100.36 J/mol of isothermal enthalpy release on
separation into their two-phase mixtures. The earlier degree-six law
predicts 120.73–121.30 J/mol for the same comparison. All three predict
a homogeneous state at the two independent high-temperature diffraction
points. The enthalpy difference is a model prediction without a matched
calorimetric observation.
[Delacourt et al.](https://doi.org/10.1016/j.solidstatesciences.2005.08.019) · [Degree-six enthalpy comparison](lfp-entropy-degree-six-findings.md)

The independent audit checked both warming minima, four closure maxima,
four trial tangent slopes and both graphical margins. It rejected a
false reported margin even with the modified outcome's matching digest.
Both certificates replayed byte for byte in a read-only, network-denied
Gitless export. The native pack study reproduced its 824 modeled
scenarios and its 31 stored FND-01 envelopes passed separate checks.
[Exact outcome](../../../../successors/lfp-entropy-quintic-margin-v1/results/study.json) · [Verification](lfp-entropy-quintic-margin-verification.json)
