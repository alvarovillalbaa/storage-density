# EN-02: finite-domain gradients and phase-separation onset

The closed one-dimensional regular-solution model now separates infinitesimal
growth, a sufficient global uniform-minimum proof and finite-amplitude energy.
All 1,470 authored modal cases remain: 288 GROWING, three MARGINAL and 1,179
DECAYING. Of these, 152 have negative bulk curvature but no growing finite-domain
mode. Negative homogeneous curvature alone therefore does not imply growth in
this bounded gradient model. This is known continuum theory evaluated under
explicit authored assumptions, not new material discovery or physical validation.

The [protocol](../../../../successors/finite-gradient-v1/protocol.json),
[derivation](../../../../successors/finite-gradient-v1/reference.md),
[study](../../../../successors/finite-gradient-v1/results/study.json) and
[independent arithmetic audit](../../../../successors/finite-gradient-v1/results/audit.json)
retain seven inherited interactions, 21 means and ten positive gradient cards:
70 continuous spinodal profiles, 1,470 modal cases and 280 center-composition
energy trials. These are authored dimensionless combinations, not observations
or independent statistical samples. No chemical reference, source OCV/SOC curve,
particle size, temperature or mobility is fitted.

| Interaction w | Cases | Growing | Marginal | Decaying | Global uniform-minimum certificates | Negative bulk without growth |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 210 | 0 | 0 | 210 | 210 | 0 |
| 1 | 210 | 0 | 0 | 210 | 210 | 0 |
| 2 | 210 | 0 | 0 | 210 | 210 | 0 |
| 201/100 | 210 | 1 | 0 | 209 | 189 | 9 |
| 3 | 210 | 64 | 1 | 145 | 84 | 46 |
| 4 | 210 | 93 | 1 | 116 | 63 | 57 |
| 6 | 210 | 130 | 1 | 79 | 42 | 40 |

On normalized s in [0,1], the functional is the average of
`f_w(c)+b*c_s²/(2*pi²)`, where the parent bulk free energy is
`f_w(c)=c*ln(c)+(1-c)*ln(1-c)+w*c*(1-c)` and b=(pi*lambda/L)²>0. The closed
constant-positive-mobility dynamics have natural/no-flux boundary conditions
and conserve the fixed mean. The constant n=0 direction is excluded. The full
mean-zero cosine spectrum is `sigma_n=-n²*[f''_w(x)+b*n²]`, with rates per
normalized time theta. Pi is absorbed algebraically into exact rational b;
no approximate physical length or seconds are silently supplied. Increasing b
can represent shorter L relative to lambda or a larger penalty at fixed L.

All 2,941 retained mode rows include every growing/neutral mode and the first
strictly decaying mode in each case. Each of 1,470 tail certificates proves all
later modes decay and have smaller growth rates; the finite mode list alone
would not establish this. One exact maximum-growth tie is retained: at w=3,
x=1/2,b=2/5, modes n=1 and n=2 both have sigma=8/5. No floating argmax breaks it.

For every possible mean, let v=2w-b. When v>4 the open growing interval has
endpoints `(1-sqrt(1-4/v))/2` and its reflection. The endpoints are marginal.
At v=4 only the center is marginal; below it every mean decays linearly. The
complete 70-profile table retains exact rational square-root bounds. Below is
the full ten-card slice at w=3. Brackets round outward to eight decimals and
enclose mathematical arithmetic, not physical uncertainty. Counts refer to
the 21 registered means, while interval widths describe the continuous domain.

| Gradient b | Continuous spinodal status | Growing-interval width | Sampled growing | Sampled marginal | Global certificate |
| --- | --- | --- | ---: | ---: | --- |
| 1/100 | OPEN_GROWING_INTERVAL | [0.57638560, 0.57638561] | 11 | 0 | False |
| 1/16 | OPEN_GROWING_INTERVAL | [0.57124057, 0.57124058] | 11 | 0 | False |
| 1/4 | OPEN_GROWING_INTERVAL | [0.55167728, 0.55167729] | 11 | 0 | False |
| 2/5 | OPEN_GROWING_INTERVAL | [0.53452248, 0.53452249] | 11 | 0 | False |
| 1/2 | OPEN_GROWING_INTERVAL | [0.52223296, 0.52223297] | 11 | 0 | False |
| 1 | OPEN_GROWING_INTERVAL | [0.44721359, 0.44721360] | 9 | 0 | False |
| 2 | CENTER_MARGINAL_ONLY | [0.00000000, 0.00000000] | 0 | 1 | True |
| 4 | STRICT_DECAY_ALL_MEANS | [0.00000000, 0.00000000] | 0 | 0 | True |
| 8 | STRICT_DECAY_ALL_MEANS | [0.00000000, 0.00000000] | 0 | 0 | True |
| 12 | STRICT_DECAY_ALL_MEANS | [0.00000000, 0.00000000] | 0 | 0 | True |

Since f''>=4-2w, the sharp mean-zero Neumann Poincare inequality gives
`E[c]-E[x]>=(4-2w+b)/2*integral((c-x)²)`. A strict Taylor remainder for every
nonuniform field resolves equality. Thus b+4-2w>=0 certifies a unique global
uniform minimum at fixed mean: 1,008 registered cases. This includes all three
marginal centers (w,b)=(3,2),(4,4),(6,8); zero linear growth there does not imply
an alternative equal-energy nonuniform phase. The other 462 cases retain
NOT_DETERMINED global status. Local decay by itself does not certify global
optimality, metastability or a lower-energy equilibrium. No finite-domain
miscibility gap or general nonlinear phase map has been solved.

At center mean 1/2, the admissible fields `c(s)=1/2+a*cos(pi*s)` obey the exact
mean and both boundaries. Four fixed amplitudes are tested in every profile.
Sixteen positive entropy-series terms and a rational geometric remainder give
87 lower-energy and 193 raised-energy trials, with no unresolved slot. A
negative upper bound exhibits only that lower-energy admissible field; it is
not a stationary phase, global optimizer, dynamical path or nucleation barrier.
A positive bound excludes only that trial. The table below is the full four-
amplitude slice at w=201/100,b=1/100. The same linearly growing first mode has
a positive energy difference at the largest selected amplitude. Brackets round
outward to 12 decimals in dimensionless average free energy per site.

| Cosine amplitude a | Energy difference | Trial status |
| --- | --- | --- |
| 1/256 | [-0.000000038031, -0.000000038030] | LOWER_ENERGY_TRIAL |
| 1/64 | [-0.000000580540, -0.000000580539] | LOWER_ENERGY_TRIAL |
| 1/16 | [-0.000002096201, -0.000002096200] | LOWER_ENERGY_TRIAL |
| 1/4 | [0.001981882020, 0.001981882021] | RAISED_ENERGY_TRIAL |

The independent implementation imports neither primary model nor study. It
rebuilds 94,080 modal-operator eigenvalues, all 1,470 infinite-tail certificates,
700 reflection pairs and 1,323 ordered-gradient comparisons. A separate
17-term recurrence and next-term tail enclose all 280 trial energies more
tightly inside the primary intervals; 4,760 recurrent terms are checked.
Decimal100-seeded square-root bounds are corrected and verified with exact
squares. These calculations share written continuum hypotheses and IO. They
do not replace independent theorem review or a formal proof checker.

The four complete CSV tables retain [profiles](finite-gradient-profiles.csv),
[states](finite-gradient-states.csv), [modes](finite-gradient-modes.csv) and
[trial energies](finite-gradient-trials.csv): 4,761 rows and 53,558 cells.
The [analysis record](finite-gradient-analysis.json) binds every table/display.
Twenty authored controls pass in each runtime, four exact study/audit phase
replays pass on Python 3.11.16/3.12.14, and 12 complete-report forgeries are
refused. Five dimensionless FND artifacts pass with 15 structured tamper refusals;
no measured dataset is invented. Five runtime readbacks pass. Native checks
retain 25 unit tests per runtime, 824 pilot/main attempts, 816 independently
accounted main rows and 31 FND records. Native synthetic pack ledgers provide
no additional electrode or material validation.

Source context: [Burch and Bazant (2009)](https://arxiv.org/html/0906.3869v1),
as recorded in the [source review](../../../../successors/finite-gradient-v1/source-review.json).
Web-rendered equations and closed-system discussion were inspected. Original
article bytes, figures and independently authenticated material data were not
acquired. Its open/reaction boundaries, material parameter choices and physical
length estimates are excluded. This study derives its stated exact certificates
for a closed scalar model and does not reproduce the full paper.

The [owner receipt](finite-gradient-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/finite-gradient-verification.json)
bind new results and preservation checks. Earlier bulk coexistence, finite-rest
LFP descriptors, voltage-model transfer failures, oxygen results and pack SDK
remain unchanged. Current Storage Guard prevents source export/fresh installation;
no environments, dependencies, branches, commits, PRs, infrastructure or hardware
were created. Recovered-laptop work remains unmerged and the portfolio goal is
active. Material-compatible gradient/mobility/geometry, surface and elastic
characterization, nonlinear equilibria/dynamics and uncertainty-aware independent
physical evidence remain required before interpreting this as a real particle,
charging rate, cell voltage or pack-energy prediction.
