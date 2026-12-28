# Current timing can disappear into nuisance parameters

Version: `en02/matched-current-design/1.0.0`.

The [protocol](../../../../successors/matched-current-design-v1/protocol.json)
and [local freeze](../../../../successors/matched-current-design-v1/freeze.json)
precede an exact enumeration of 924 authored current patterns. Every pattern has
the same 600 s duration, 600 As charge, 2 A peak and 1200 A²s squared-current integral.
Those equalities do not establish equal actual energy,heat,temperature or aging.
No current is issued to a device and no source voltage is fitted.

The new family uses an exact pre-input voltage anchor,quadratic planned-charge
drift,an ohmic term and a one-RC feature. Four authored known-retention cards
and 12 slot-end observations define the finite problem. The primary criterion
maximizes the worst-card Rp sensitivity after unconstrained compensation by
charge trend,R0 and unknown initial polarization. The known-zero-initial card
is a separate optimistic control. This is a quadratic-family benchmark,not a
new qualification of the earlier monotone eight-column model or physical Rp.

For target feature x and nuisance columns B,the squared profile gain is
`G=min_c ||x-Bc||²/12`, in A². A change delta_Rp in ohms gives minimum
model-voltage-change RMS `abs(delta_Rp)*sqrt(G)`. There is no measured noise
model,parameter confidence interval or physical coefficient-feasibility bound.

| Mathematical pattern role | Binary pattern | Worst G, known-zero initial, A² | Worst G, free initial, A² |
| --- | --- | ---: | ---: |
| Free-initial optimum | 001111110000 | 0.000736493897018 | 0.000431160499415 |
| Early block / known-initial optimum | 111111000000 | 0.00201488122418 | 2.58328433856e-07 |
| Late block | 000000111111 | 2.7699033543e-08 | 2.76990297602e-08 |
| Alternating, high first | 101010101010 | 2.29923134637e-05 | 0 |
| Alternating, low first | 010101010101 | 1.69293950085e-05 | 1.65952419408e-05 |

These are rounded descriptive values;the [all-pattern CSV](input-design-all-patterns.csv)
retains every exact score. The [six comparison roles](input-design-comparisons.csv)
retain both the early-block reference and its coincident known-initial optimum.
Each objective has one exact maximizing pattern in this library. All background
matrices have their declared rank,which does not prevent the Rp feature from
lying in their span. The high-first alternating pattern has exactly zero free-
initial gain in all four retention cards; no row or zero score is discarded.

Under the free-initial objective,the best pattern's model RMS sensitivity is
40.853886 times the early block and 5.097153 times the low-first alternating
pattern. These are square roots of the exact squared-gain ratios,not measured
estimation improvements. No finite ratio is reported against the zero-gain
high-first alternating pattern. Optimizing under a known initial-state
assumption selects the early block instead,which loses most of its modeled
sensitivity when the state is allowed to compensate.

## Postcapture explanation of the exact zero

This is explanatory algebra after seeing the frozen outcome,not another
preregistered experiment or observation. For high-first alternating bits,
`b_k=1-b_(k-1)` with b0=0. With current amplitude A,the slot-end RC feature obeys

`x_k = A*(1-a)/(1+a)*b_k + A*a/(1+a)*(1-a^k)`.

The first term lies in the ohmic-current column and the second in the free
initial-state column. The recurrence residual has bit coefficient
`(1+a)*C-A*(1-a)` and constant `D*(1-a)-a*C`;both vanish for the two coefficients
above,with zero initial feature. Thus the sampled Rp direction can be absorbed
without even using charge-drift columns. This identity holds for 0<a<1 at these
slot-end samples. It is not a continuous-time all-observation equivalence.
The [analysis record](input-design-analysis.json) retains both polynomial
coefficient checks and 48 exact sample equalities across the registered cards.
Within-slot observations,an independently known ohmic drop or initial state
would change the information contract and require a separately fixed study.

The [independent audit](../../../../successors/matched-current-design-v1/results/audit.json)
reconstructs all 7,392 score/rank profiles using direct finite convolution and
exact normal equations,compared with the primary held-state recurrence and
orthogonal projection. It checks 2,772 resource equalities and 1,848 global maximin
inequalities,including all ties and the exact zero. All arithmetic determining
the optima is rational;no floating rank threshold or sampled search is used.
Both implementations share the written model and objective;this is not a
formal proof or independent physical validation.

The [verification receipt](input-design-verification.json) records 25 authored
controls per Python 3.11/3.12 runtime, four exact phase replays, 12 rejected complete-
report corruptions, FND-01 metadata/integrity checks, native pack regression and
preservation of older sources and outcomes. FND's first metadata refusal is
retained:its legacy mutable-token rule treated the physical word current in
the release name as an alias. New envelopes instead pin the exact source-freeze
SHA and a versioned pulse-profile schema;the scientific payloads remain fixed.

A fresh ordinary NASA source HEAD again failed DNS. B0045–B0048, their four frozen
models and source admission requirements remain unchanged. No new raw cell,
discharge or measured voltage was acquired, decoded or scored. Prior 112 exposed
discharges,voltage failures,coefficient-boundary denials and all chemistry
outcomes remain historical. Storage Guard still blocks source-copy export and
fresh installation;no dependency or environment was installed.

[Grandjean et al. (2017)](https://www.mdpi.com/1996-1073/10/1/90) provide context
for separating model identifiability from data-dependent parameter estimation.
This benchmark imports no measurements or parameter values from that paper
and claims no new general optimal-design theorem.

The next useful empirical step remains rights-cleared new-cell acquisition
and independently characterized voltage/current timing,noise,state history and
temperature. The ideal pulses,known-retention cards,unconstrained coefficients
and exact anchor supply no physical experiment approval, hardware feasibility,
chemistry ranking, thermal/lifetime calibration or operating authority.
