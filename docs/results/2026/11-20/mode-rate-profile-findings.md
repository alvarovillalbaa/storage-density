# Conditional rate ambiguity of normalized LFP witnesses

The [new successor](../../../../successors/mode-rate-profile-v1/README.md)
profiles all 68 active positive modes of the nine newly realized whole-curve
witnesses. The 1 mV corridor admits 54 bounded profiles, eight fast unbounded
profiles, five slow unbounded profiles and one profile covering all positive rates.
No profile side remains unresolved. These are conditional mathematical families
of exposed-point fits, not identified physical RC parameters.

| Complete profile classification | Modes |
| --- | ---: |
| Bounded interval with both boundaries enclosed | 54 |
| Arbitrarily fast positive rates compatible | 8 |
| Arbitrarily slow positive rates compatible | 5 |
| Every finite positive rate compatible | 1 |

Including the last row, nine profiles admit arbitrarily fast rates and six admit
arbitrarily slow rates. Fourteen distinct modes have an unbounded direction.
Seven fast-unbounded and four slow-unbounded modes have normalized mass at least
1 mV. Thus the ambiguity is not confined to modes smaller than the error budget.
The all-rates mode is `bse_charge:SOC:60:mode:1`.

For example, `apr_charge:SOC:40:mode:7` admits arbitrarily fast finite rates even
with its normalized mass and all other normalized coefficients fixed. Its current
mathematical time constant is approximately 0.9375 s, while source readings are
about one minute apart. This is a source-point ambiguity of this fit family,
not a measured subsecond process. At the other end,
`apr_charge:SOC:20:mode:0` admits arbitrarily slow finite rates. Its already
extreme current mathematical time constant is 103,079,215,104 h. Neither number
is a physical parameter estimate.

The complete [profile table](mode-rate-profile-profiles.csv) retains exact masses,
dimensionless rates, window durations, inner compatible intervals and their
mathematical tau=T/x transforms. The selected mass, every other normalized mode
and relative-to-end offset are fixed for each profile. Original exponential
amplitude and free asymptote vary with rate. Each profile changes one mode alone;
combining interval endpoints into a simultaneous parameter box is unsupported.
Outer exclusions do not apply to jointly refitted models.

There are 121 finite boundary brackets, each established by one full-point
feasible inner endpoint and one strictly excluded outer point. All succeeded at
the first registered relative backoff. The maximum actual relative bracket width
is below 0.0000021; it is a numerical enclosure, not a confidence interval. Fifteen
compatible closure sides prove all intermediate positive finite rates through
monotonicity. Zero and infinite rates are never admitted as finite primal modes.
The [interval proof](../../../../successors/mode-rate-profile-v1/reference.md)
explains why this covers continuous rate intervals rather than a sampled grid.

All 18 parent roles remain, including the two older finite witnesses and seven
excluded roles that are not reprofiled. Both source readers reparse 25,938 voltage
samples. The nine eligible curves contain 12,969 samples; their 68 modes produce
97,988 mode/source roles. The 325 full-point endpoint cards account for 468,325
point checks, plus 121 outer-point exclusion checks in each arithmetic route.
The old full-point primal prediction enclosures are accepted pinned proof and
reused by interval subtraction, not globally recomputed as new parent proof.

Separate alternating-series primary and positive-series independent ratio bounds
agree on every new endpoint and exclusion certificate. Twenty synthetic controls
per runtime, four exact certificate-phase replays across existing Python 3.11 and
3.12, 14 complete-report refusals and five FND artifacts with 15 tamper refusals
pass. Captured floating proposals are replay inputs; floating discovery is not
rerun or claimed identical across runtimes. Five complete CSV tables reconcile
668 rows and 7,728 cells. The original native 25 tests per runtime, 824 pilot/main
attempts, 816 independent Decimal main rows and 31 FND records remain unchanged.

The [owner verification](mode-rate-profile-verification.json) and
[workspace verification](../../../../../docs/results/2026/11-20/mode-rate-profile-verification.json)
bind these results and preserve earlier evidence, repository identities and
unrelated work. No source value, clock, frozen code or first outcome is changed.

The source workbook/header and article-processing/metrology gaps remain open.
This study adds no measurement, specimen identity, calibration, independent
holdout, between-sample error bound, equilibrium, physical RC identification,
chemistry/pack improvement or native admission. No hardware, operating authority,
publication or recovered-laptop merge is introduced. The 30 GiB storage reserve
still fails; existing interpreters were reused and source export/fresh installation
remain unverified. Next: register independently supported physical amplitude,
time-scale, asymptote and metrology constraints before a constrained joint refit
or prospective physical validation.
