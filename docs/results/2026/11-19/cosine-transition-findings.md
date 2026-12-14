# A smoother transition is not a uniformly lower-energy competitor

The [new successor](../../../../successors/cosine-transition-v1/README.md)
compares C1 cosine transitions with the accepted linear transitions at identical
endpoints,mean and closed gradient functional. Both widths are minimized over
their entire admissible intervals. No new uniform-state exclusion is found:
the1470states retain1072uniform global certificates,288unstable exclusions,
16strict-local/non-global exclusions and94unresolved global questions. This
null classification result is retained rather than presented as a solved phase map.

The calculation keeps all11760fixed endpoint slots. There are5180inventory
refusals and6580eligible paired minima. Cosine has strictly lower minimum energy
in1471pairs;linear has strictly lower minimum energy in5109. None of those
paired enclosures overlap. The new family has1419negative upper energies and
5161nonnegative lower energies,versus1423negative slots in the linear parent.
These repeated trial slots are not independent physical samples or stable phases.

Selecting the best of the eight endpoint pairs separately within each shape
gives a cosine advantage in288states and a linear advantage in1182. This is
a different denominator from the6580eligible paired endpoint comparisons.
Every existing exclusion is preserved even when the new shape does not improve
it. All16previous strict-local/non-global cases also have negative cosine
witnesses,but no formerly unresolved state acquires one.

| w | States | Best cosine lower | Best linear lower | New uniform exclusions | Global unresolved |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0 | 210 | 0 | 210 | 0 | 0 |
| 1 | 210 | 0 | 210 | 0 | 0 |
| 2 | 210 | 0 | 210 | 0 | 0 |
| 201/100 | 210 | 1 | 209 | 0 | 0 |
| 3 | 210 | 67 | 143 | 0 | 30 |
| 4 | 210 | 96 | 114 | 0 | 32 |
| 6 | 210 | 124 | 86 | 0 | 32 |

## What changes in the trial

The unchanged model and its closed-boundary scope are motivated by the primary
[Burch and Bazant paper](https://arxiv.org/html/0906.3869v1),inspected2026-11-19.
No specimen coefficient,physical length,reaction result or source figure is
imported. The [new derivation](../../../../successors/cosine-transition-v1/reference.md)
uses c=l+(1-2l)*(1-cos(pi*u))/2between the same plateaus. Its average is1/2,
so the parent's exact inventory identity and width cap still apply. Zero slope
at joins and endpoints makes this a C1 static H1 competitor,not a stationary
chemical-potential profile or nonlinear trajectory.

The energy remains DeltaE=C+A*tau+G/tau,with the same plateau C and inventory
cap. For the cosine shape,G=b*(1-2l)^2/16. Its gradient cost at the SAME width
is larger than the linear cost,while its bulk-potential average can be smaller.
There is therefore no assumed universal benefit from smoothing. The exact mean
entropy is ln((1+q)/4)+1-q,q=2sqrt(l*(1-l));an alternative r=(1-2l)/(1+q)
identity supplies the separate audit. Continuous-width optimization retains
cap minima,interior square-root supports and actual rational-width witnesses.

For w=6,b=4,m=1/2(`w6:b7:x10`),the cosine best-family minimum has outward
enclosure `[-0.205336768508,-0.205336768507]`,while the linear family has
`[-0.175326421391,-0.175326421390]`. Their difference is enclosed by
`[-0.030010347118,-0.030010347117]`. Both already disprove uniform global
minimality here;the lower new energy is not a new phase classification or a
globally minimal nonuniform field.

For w=0,b=12,m=1/100(`w0:b9:x0`),the cosine minimum instead lies in
`[41.458401409474,41.458401409475]`and the linear minimum in
`[33.610691466757,33.610691466758]`. The new-minus-old interval is
`[7.847709942717,7.847709942718]`. Uniform composition remains independently
certified global;the positive competitor energies only compare these two
restricted families. Every number here is dimensionless,not Wh or material data.

## Verification and remaining question

The primary uses accepted24term logarithms,80bit square-root enclosures and
96bit outward coefficient rounding. The separate audit uses96bit roots,
accepted reciprocal-first96term logs and a different integrated-entropy identity.
It checks147uniform cards,56transition cards and80exact gradient cards,
6580inventory identities and actual-profile upper witnesses,5433cap minima,
1147interior supports,5180inventory refusals,288retained negative-mode witnesses
and all1470combined classifications. It imports no new primary constructor or
optimizer. Canonical source,the written integral theory and accepted elementary
width/negative-mode arguments are shared or reused;this is not a formal proof checker.

The [study](../../../../successors/cosine-transition-v1/results/study.json),
[audit](../../../../successors/cosine-transition-v1/results/audit.json),
[full state table](cosine-transition-states.csv),
[all paired trials](cosine-transition-trials.csv.gz) and
[coefficient cards](cosine-transition-coefficients.csv) retain the complete result.
The [owner verification](cosine-transition-verification.json) and
[portfolio verification](../../../../../docs/results/2026/11-19/cosine-transition-verification.json)
bind controls,replays and preservation evidence. Scientific replay compares all
canonical uncompressed trial bytes;original gzip containers are separately
hash-bound. Compression reproducibility is not substituted for scientific replay.

The first workspace closure failed on an erroneous aggregate CSV counter after
a textual substitution. The [preserved failure](../../../../../docs/results/2026/11-19/cosine-transition-closure-attempt-1.json)
records the prior checker hash and correction. The corrected totals are13,625
rows and232,765cells,checked cell by cell;frozen scientific code and outcomes
remain unchanged.

The same94global questions remain. Replacing these fixed-endpoint linear ramps
with cosine ramps is insufficient to resolve them. Sharper all-field bounds,
asymmetric endpoints or independently justified stationary competitors remain
possible next mathematical work;failure of this family is not failure of all
nonuniform fields. The19stationary-fundamental global questions,six energy-sign
indeterminacies,failed audits and measured-voltage/transfer failures stay unchanged.

No new physical parameter,measurement,source case,calibrated uncertainty,
chemistry ranking,OCV,hysteresis,nucleation barrier,time,pack prediction or
hardware qualification follows. Source export/fresh installation remain
unexecuted while Storage Guard fails. Native original main-phase proofs are
reused through preserved hashes;the current new/parent phase replays and25-test
native suites are separate evidence. No installation,Git publication,recovered-
laptop merge or operating authority is implied. The portfolio goal remains active.
