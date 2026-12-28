# Positive sixth-order energy on the zero-quartic locus

The [protocol](../../../../successors/zero-quartic-sixth-v1/protocol.json) and
[full-complement derivation](../../../../successors/zero-quartic-sixth-v1/reference.md)
resolve the parent's local uncertainty at positive-stiffness zero-quartic
points. For q=m*(1-m) in the open interval (0,1/4), the reduced coefficient is

    Q6=(1-9*q+29*q^2-31*q^3)/(192*q^5*(1-4*q)).

The numerator's cubic Bernstein coefficients on t=4*q are 1, 1/4, 5/48 and
5/64. They are all positive, while the denominator is positive. Together with
the full-complement remainder estimate, this proves **strict local uniform
H1 minimality on the entire interior positive-stiffness zero-quartic locus**.
This is an all-field local result for the written dimensionless functional,
not an inference from eight sampled roots or three-mode perturbations alone.
The w=2, mean-half, zero-stiffness endpoint is excluded.

All **eight inherited algebraic boundary views** have positive Q6 enclosures.
The four lower-composition roots are shown below; reflection gives the other
four and preserves b0 and Q6. All printed endpoints round outward.

| w | Mean lower | Mean upper | b0 lower | b0 upper | Q6 lower | Q6 upper |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 201/100 | 0.472606065037 | 0.472606065038 | 0.007957007657 | 0.007957007658 | 141.340802565577 | 141.340802565578 |
| 3 | 0.241450906279 | 0.241450906280 | 0.540065077529 | 0.540065077530 | 12.661821894662 | 12.661821894663 |
| 4 | 0.169481469435 | 0.169481469436 | 0.895582876763 | 0.895582876764 | 47.738248085133 | 47.738248085134 |
| 6 | 0.106765798951 | 0.106765798952 | 1.514177490730 | 1.514177490731 | 404.095846235616 | 404.095846235617 |

Roots are defined exactly by the parent's polynomial, not by any printed
decimal or interval endpoint. The numerical boxes enclose those algebraic
parameters. Primary 128-bit outward dyadic coefficient arithmetic and separate
128-step root/192-bit coefficient checks retain computational uncertainty.
No interpreter integer-string guard is disabled.

## A finite three-mode illustration

The third harmonic matters: after minimizing over its amplitude, it lowers
the sixth coefficient by a positive amount. At each root the registered field
is c=m+a*cos(pi*s)+d*a^2*cos(2*pi*s)+e*a^3*cos(3*pi*s), with d and e from
the complement reduction. Every field conserves inventory, stays between zero
and one, and satisfies both no-flux boundaries.

All **24 fixed finite curves have positive excess-energy intervals**. The
primary integrates through Taylor order eight with a ninth remainder; the
separate checker integrates through order ten with an eleventh remainder.
Every tighter interval is inside the corresponding primary interval. At the
lower w=4 root, the outward normalized energy bounds are:

| Amplitude step | a | Excess energy divided by a^6, lower | Upper |
| --- | --- | ---: | ---: |
| 12 | 43/1048576 | 47.738247889493 | 47.738249223441 |
| 14 | 43/4194304 | 47.738054122114 | 47.738394889729 |
| 16 | 43/16777216 | 47.688584543297 | 47.775821040427 |

Smaller amplitude does not automatically narrow the normalized numerical
enclosure: fixed inherited root uncertainty is amplified by division by a^6.
No monotone numerical convergence claim is made. The exact positivity identity
and full-complement estimate supply the local theorem; the finite examples
are separately retained consistency checks, not a substitute for that proof.

The [eight-boundary table](zero-quartic-sixth-boundaries.csv),
[24-curve table](zero-quartic-sixth-trials.csv),
[seven-interaction table](zero-quartic-sixth-interactions.csv) and
[analysis](zero-quartic-sixth-analysis.json) retain exact rational values and
every fixed slot. The [first study](../../../../successors/zero-quartic-sixth-v1/results/study.json)
and [separate audit](../../../../successors/zero-quartic-sixth-v1/results/audit.json)
retain all classifications and checks. All 147 parent view IDs, 1,470 source
state IDs and the canonical state payload hash are rejoined. The original
parent zero-quartic uncertainty remains in its frozen version; this successor
supplies the new conclusion without rewriting it.

Thirty source-free controls pass on each interpreter, including formal-series
checks with arbitrary fourth-order complement corrections. Four exact new
phase replays and four parent phase replays pass. Twelve complete report
forgeries and 15 FND tamper cases are rejected; five derived artifact envelopes
claim no new dataset. Analysis reproduces on both runtimes. Native checks
retain 25 unit controls per runtime, 8 pilot/816 main replay, independent energy
accounting of all 816 main rows and 31 FND envelopes. The
[owner receipt](zero-quartic-sixth-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-20/zero-quartic-sixth-verification.json)
bind current checks and preservation of earlier science and other repositories.

The two implementations share written theory, source roots and Fraction
primitives. This is not a formal proof checker or independent physical
validation. All 1,470 old state dispositions, 56 unresolved global critical
intervals, stationary questions, sign indeterminacies, failed audits and
measured-model negatives remain unchanged. No global phase map, nonuniform
optimizer, stationary branch unfolding, physical material coefficient,
kinetic time, barrier, hysteresis, OCV or battery performance is established.
Source export/fresh installation remain storage-gated. No hardware,
publication, operating authority or recovered-laptop merge occurred.
The next open scientific boundary is global energy/phase classification or a
separately declared parameter unfolding, with physical identification still
requiring its own evidence.
