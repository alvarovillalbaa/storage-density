# NASA V/I/T discharge intake and cutoff accounting

The [successor](../../../../successors/nasa-discharge-intake-v1.0.1/README.md)
retains 56 complete discharge records with 32,676 paired time/V/I/T points from
two selected source-labeled cell histories. All 56 pass the declared digital
shape/finiteness/time checks. No complete voltage/time or multichannel trace
duplicate was found within or between these selected records. This does not
establish specimen independence or physical model validity.

Matching the first downward 2.7 V reporting endpoint reproduces every recorded
Capacity scalar within an outward 0.142801% discrepancy bound. Whole-record
integration and the declared experiment stop voltages produce larger values;
none of those 112 alternatives meets the authored 1% descriptive diagnostic.
The result supports keeping reporting cutoff separate from experiment stop,
without asserting the original reduction algorithm or physical integration error.

| Selected cell | Source operations | Discharges | Recorded points | Max absolute charge difference at 2.7 V (%) | Whole-record charge difference (%) | Experiment-stop charge difference (%) |
| --- | --- | --- | --- | --- | --- | --- |
| B0025 | 80 | 28 | 16,338 | <=0.139490 | [1.666902, 2.845988] | [1.274694, 2.398123] |
| B0026 | 80 | 28 | 16,338 | <=0.142801 | [1.742800, 3.003764] | [1.189799, 2.355196] |

Displayed bounds are rounded outward from exact rational calculations. They
describe differences from source scalars, not uncertainty intervals. The
[full summary](nasa-discharge-numerical-summary.json) and
[168-row ledger CSV](nasa-discharge-ledgers.csv) retain all three endpoints,
signed measured-current and load-current charge/energy, and source comparisons.
Both cells retain all 31 charge, 28 discharge and 21 impedance operation dates;
only discharge numeric channels are analyzed. Source dates have no established
timezone or authenticated earlier life history.

The [source package README](../../../../successors/nasa-discharge-intake-v1.0.1/source/SOURCE-README.txt)
describes pulsed discharge and stop voltages of 2.0/2.2 V for these cells while
labelling Capacity at 2.7 V. Actual MAT fields name load channels differently
from that README; [schema probes](../../../../successors/nasa-discharge-intake-v1.0.1/schema-probe-discharge.json)
retain this difference. Explicit current signs and source field names are
preserved. No samples are sorted, imputed, removed or sign-clipped.

All 56 traces have recorded gaps above the two-second diagnostic, with a maximum
bounded upward by 12.063000 s. Charge assumes linearly interpolated current;
terminal energy integrates the product of linearly interpolated voltage and
current, separately from endpoint-power trapezoids. These conventions do not
establish the waveform of a pulsed load between samples. Sensor uncertainty and
physical accuracy remain unresolved even when source Capacity agrees closely.

The [first report](../../../../successors/nasa-discharge-intake-v1.0.1/results/study.json)
and [audit](../../../../successors/nasa-discharge-intake-v1.0.1/results/independent.json)
are sealed and exclusive. The audit passes 198,543 checks, including 196,056
primitive numeric scalar decodes through a second byte-decoding route and
1,008 independent Decimal Simpson/Fraction antiderivative comparisons. Their
maximum absolute difference is 4.1e-88; this is numerical implementation
agreement, not physical error. The MAT tree parser remains shared and trusted;
no independent full MATLAB reader was executed.

Thirty-one artificial binary/analytic controls pass on existing Python 3.12.14
and 3.11.16. Four [byte-exact replays](nasa-discharge-replay.json) and twelve
[complete-report forgery refusals](nasa-discharge-forgeries.json) pass. Two
[FND envelopes](nasa-discharge-fnd.json) distinguish the released source archive
from the derived audit; three tamper controls pass on the existing 3.12 runtime.
The [native verifier](nasa-discharge-native-checks.json) retains 25 unit tests,
824 pilot/main attempts, 816 independent balances and 31 original envelopes.
The [canonical verification](nasa-discharge-verification.json) records closure.

The official [NASA PCoE catalog](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/)
directly links the acquired archive and attributes it to B. Saha and K. Goebel,
NASA Ames, 2007. The selected nested package was acquired with exact HTTP ranges,
ETag and CRC checks: 11,191,927 transferred source bytes rather than the entire
209,708,670-byte outer archive. The retained package contains four cell files;
only B0025/B0026 are decoded, and B0027/B0028 remain unparsed. The first report's
two-history counter refers to its two registered selected/decoded histories.
The [earlier acquisition](../../../../successors/nasa-discharge-intake-v1/README.md)
did not fetch its oversized package; its original plan and exclusion remain intact.

The [NASA portal](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets)
does not specify a redistribution license. This is local research intake, with
attribution and no redistribution permission inferred. Both proposed partition
roles are quality-exposed, so there is no untouched confirmatory holdout. No
cell/pack model, chemistry ranking, thermal response or lifetime is calibrated
or validated. The earlier voltage-only duplicate and every earlier negative
chemical/model finding remain preserved. Storage Guard reported 19.9 GiB free
against 34 GiB required; no installation, dependency change, current copied
source export or fresh-install proof was performed. No publication, commit,
infrastructure action, recovered-laptop merge or operating authority is implied.
