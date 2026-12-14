# EN-02 oxygen reduction inversion

At the fixed numerical fugacity benchmark, all three 513.85 K cases require
negative water pressure to reconcile the reported oxygen mean with their
inherited PR liquid-composition boxes. Water pressure alone cannot close that
conditional discrepancy, even when allowed the permissive range from zero to
total pressure. The three 561.15 K cases pass this necessary algebraic test.
Passing it does not make the required water pressure physically appropriate.

The [sealed successor](../../../../successors/reduction-inversion-v1/README.md)
inverts the source relation `k=phi*(P-Pwater)/x`. It preserves the two source
means and all six fixed PR models. Its
[first study](../../../../successors/reduction-inversion-v1/results/study.json)
uses the exact serialized parent proxy, candidate composition and estimated
vapor fraction to define its numerical processing benchmark. These scalars
are not exact physical properties or original experimental reduction inputs.
The model composition boxes and their global proof are inherited, not rerun.

| Nominal T (K) | Authored interaction | Required water pressure (MPa), fixed fugacity | Required fugacity multiplier, fixed water pressure |
| --- | --- | --- | --- |
| 513.85 | -0.05 | [-2.072481, -2.054953] | [2.643670, 2.648964] |
| 513.85 | 0 | [-1.056297, -1.040799] | [2.337433, 2.342114] |
| 513.85 | 0.05 | [-0.158603, -0.144898] | [2.066905, 2.071044] |
| 561.15 | -0.05 | [2.040780, 2.061279] | [2.018418, 2.022459] |
| 561.15 | 0 | [2.942575, 2.961272] | [1.840997, 1.844683] |
| 561.15 | 0.05 | [3.764073, 3.781129] | [1.679374, 1.682737] |

Displayed endpoints are rounded outward. Their widths propagate only the
inherited model composition boxes through exact benchmark algebra. They are
not confidence intervals or measurement-error bounds. The
[exact summary](reduction-inversion-numerical-summary.json),
[case CSV](reduction-inversion-cases.csv) and
[joint tradeoff CSV](reduction-inversion-tradeoff.csv) retain full rational
endpoints. Thirty registered views accompany the explicit continuous relation
`Pwater(r,x)=P-k*x/(r*phi0)`; no uncomputed curve behavior is inferred from
the five views alone. Required changes are not fitted or recommended corrections.

The [audit](../../../../successors/reduction-inversion-v1/results/independent.json)
passes 226 exact cross-multiplied checks using separate Fraction code, without
calling the primary interval/inversion functions. Twenty-four distinct analytic
controls pass on existing Python 3.12.14 and 3.11.16. Four
[byte-exact replays](reduction-inversion-replay.json) reproduce the primary and
audit reports on both runtimes. Twelve
[full-report malformed/forged controls](reduction-inversion-forgeries.json)
are refused. One derived [FND envelope](reduction-inversion-v1.artifact.json)
and three [tamper controls](reduction-inversion-fnd.json) pass on the existing
3.12 environment; integrity is not physical validation.

The [source audit](../../../../successors/reduction-inversion-v1/source-audit.json)
records visual inspection of original method PDF pages 12–13 and the official
CDC metadata. No raw repeats, original generalized-chart values or original
water-pressure values were recovered. A
[2023 research article](https://www.frontiersin.org/journals/nuclear-engineering/articles/10.3389/fnuen.2023.1158109/full)
and its [correction](https://www.frontiersin.org/journals/nuclear-engineering/articles/10.3389/fnuen.2023.1292254/full)
were inspected for scope: their pure-water fit was not admitted at these two
temperatures. No new data or coefficients entered this calculation.

The [native verifier](reduction-inversion-native-checks.json) also passed its
25 original unit tests, exact pilot/main replays, 816 independent main-row
balances, contract/payload/bundle checks and CLI/CSV/report consistency.
All earlier scientific source files, first outcomes and failures remain
preserved. The [canonical verification](reduction-inversion-verification.json)
binds the files and portfolio-preservation checks.

These inverse requirements do not identify a physical error source. Joint
reduction assumptions, model form, measurement uncertainty and source-family
overlap remain unresolved. Neither the published means nor the model phase
compositions are established as exact physical values. There is no new fit,
holdout, calibration, reaction, hydrogen, storage/device performance or
operating authority. Storage Guard reported 20.1 GiB free against 34 GiB
required; no installation, dependency change, current copied source export or
fresh-install proof was performed. No commit, publication, infrastructure or
recovered-laptop merge was performed. Original chemical and pack negatives
retain their earlier meaning, and AE-03 receives no calibration from this work.
