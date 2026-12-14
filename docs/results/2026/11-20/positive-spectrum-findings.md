# Fixed positive-exponential catalogues tighten the LFP relaxation test

2026-11-20 · `en02/positive-spectrum/1.0.0` · exposed-record mathematical fits.

The new [protocol](../../../../successors/positive-spectrum-v1/protocol.json)
tests explicit nonnegative exponential sums on all18previously admitted LFP
relaxation curves. Both fixed7/13mode catalogues receive the same full0..24h,
12..24h and23..24h windows,without deleting or smoothing points or replacing
the printed clock. There are108fits and324authored budget screens,using25,938
unique voltage samples and80,028catalogue/sample checks. The earlier
[decreasing/convex analysis](../11-19/passive-relaxation-findings.md) remains
unchanged and supplies a rigorous broader-class lower bound.

At a1mVuniform allowance,only two full curves have positive-exponential
witnesses in either catalogue;16are excluded from each declared catalogue.
The earlier shape gate admitted12of18full curves,so10per catalogue now fail
a stricter declared class despite passing that necessary shape condition.
These extra exclusions concern the FIXED time constants,not every possible
positive spectrum or a physical battery mechanism. Expanding to13modes
resolves22strict error improvements among54paired window fits,but changes
none of the162paired budget dispositions.

| Window | Shape-compatible at1mV |7mode-compatible at1mV |13mode-compatible at1mV |
| --- | ---: | ---: | ---: |
| Full0..24h |12/18 |2/18 |2/18 |
| Tail12..24h |17/18 |17/18 |17/18 |
| Tail23..24h |18/18 |18/18 |18/18 |

For each catalogue,compatibility counts at0/0.1/1mVare0/0/2for the full
window,1/2/17for12..24h,and7/8/18for23..24h. Zero-error compatible tails
are constant at all their printed points and have zero-amplitude constant
witnesses. Across both catalogues all324decisions resolve:110compatible and
214refuted,without a numerical decision left open. Overlapping windows and
two catalogue roles are not independent specimens or repeated physical tests.

All108true-exponential optimum enclosures meet the registered1e-7Vgap target;
the largest gap is below2.938e-8V. This is computational resolution,not
instrument accuracy. The7mode constants are1/60,1/12,1/4,1,4,16,64hours;
the13mode catalogue adds1/30,1/6,1/2,2,8,32hours. They were fixed before
the full matrix and are not estimated physical rates. The whole-window
APR nominal0%discharge fit remains poor:the13mode required allowance lies
between74.325189and74.325220mV. More modes do not establish physical validity.

The floating LP supplied seed bases only. Exact sparse dual reconstruction
succeeded in85fits;23retained explicit fallback reasons(seven dual-column
failures and16empty square systems). Those23use the accepted old shape lower
bound,which is already sufficiently close to their complete positive-mode
primal witness. No invalid dual is accepted,no tolerance is weakened,and all
108gaps resolve with these fallbacks. Coefficients/intercepts are descriptive
fit variables;neither resistance/capacitance nor equilibrium voltage is inferred.

The [independent audit](../../../../successors/positive-spectrum-v1/results/audit.json)
imports neither the optimizer nor its model/study. It verifies28,899true
exponential coefficient enclosures by rational alternating Taylor bounds and
directed squaring,all80,028pointwise primal bounds,1,080robust dual mode
inequalities and108global minimax enclosures. It rechecks all54old shape
certificates across40,014points. Pinned old parsers,source records,Fraction
arithmetic,serialization and written duality are shared explicitly;this is
not an independent arithmetic library or formal proof checker.

The [fit table](positive-spectrum-fits.csv),
[budgets](positive-spectrum-budgets.csv),[mode certificates](positive-spectrum-modes.csv),
[paired catalogues](positive-spectrum-pairs.csv),
[all point predictions](positive-spectrum-points.csv.gz) and
[analysis](positive-spectrum-analysis.json) retain the full matrix. The point
CSV displays outward12decimal voltage bounds;exact full-point prediction
enclosure hashes bind in the study. Twenty authored controls per runtime,
four exact study/audit replays,12actual report/basis corruptions and21FND-01
tamper refusals pass. All651,204CSVcells receive complete readback.
The [verification](positive-spectrum-verification.json) also retains native
25unit tests per runtime,824pilot/main attempts,816independent Decimal balances
and31existing FND-01records,including their184infeasible main rows.

Source attribution:Voicila,Enache,Vilciu,Seritan(2026),
[DOI10.21227/651q-8v82](https://doi.org/10.21227/651q-8v82),
[CC BY4.0](https://creativecommons.org/licenses/by/4.0/);related
[Voicila et al.(2025),Batteries11(5),186](https://www.mdpi.com/2313-0105/11/5/186).
Exact Git blobs and canonical source hashes were reopened in place;new fits
and certificates are derived modifications without endorsement. No new raw
body,measurement or untouched holdout was acquired. The source README and
license were read;the workbook/Header,physical serials and source metrology
remain unreviewed. The Kirk,Please,Chapman abstract was reopened for slow-
relaxation context only;its physical model and parameters are not transferred.

Positive amplitudes after conditioning are an extra premise,not a consequence
of passivity alone. Budgets are deterministic sensitivities,not authenticated
noise/clock uncertainty or confidence bounds. Physical rate/amplitude support,
conditioning,temperature behavior and independent observations remain needed
before physical circuit or OCV inference. The known hidden-slow-mode ambiguity
is not removed by choosing a finite catalogue. No intrinsic hysteresis,chemical
energy,pack performance,prospective validation,hardware,operating authority or
publication follows. All old source-access/model failures remain. Storage Guard
fails at7.8GiBfree versus34GiBrequired;no environments/installations,large copies,
source export,fresh installation or recovered-laptop merge were performed.

Next:obtain independently justified clock/voltage and spectrum constraints,
then use a separately frozen model/validation question. The extra finite-
catalogue refusals alone do not identify an empirical relaxation mechanism.
