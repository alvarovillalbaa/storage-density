# LFP finite-rest voltage: source-point descriptors

The new [versioned study](../../../../successors/ocv-relaxation-v1/README.md)
asks how the published voltage evolves relative to its last stored 24-hour
point, and how charge/discharge histories differ at matching nominal SOC labels.
It retains all four selected CSV files: 5,764 source rows, 18 voltage traces,
25,938 voltage samples and two publisher battery labels. There are 162 anchor
slots, 54 finite-record settling slots and seven nominal-SOC pairs with 63
paired anchors. Four unpaired traces at nominal 0/100% remain in the analysis.

## Source and identity

The authors' [public source](https://github.com/BulyK47/battery-datasets/tree/ec8f3f3bc0898bb440432cb11a434250d6bcbb0c/ocv-relaxation-24h)
identifies APR/BATT_001 and BSE/BATT_002 as LFP batteries. Its pinned README
reports disconnected relaxation, one-minute sampling, nominal SOC conditioning,
23 degrees C +/- 2 degrees C ambient and 10 GOhm instrument input. The
workbook and Header sheet were not acquired or read. These are publisher
declarations, without independently established serial identity, actual SOC,
temperature history, sensor uncertainty or physical acquisition chronology.

[Acquisition](../../../../successors/ocv-relaxation-v1/acquisition.json)
retains seven exact Git blobs, including license, citation and method README:
253,225 bytes total, with no refetch. Each retained body's Git blob SHA-1 and
SHA-256 are checked; three Git trees are reconstructed to the reported root
tree. The commit-to-tree association is provider-reported and unsigned. Digital
identity is not physical source authentication. All bodies were exposed before
the analysis freeze; this is descriptive analysis without an untouched holdout.

Attribution: VOICILA Iulian-Teodor, ENACHE Bogdan-Adrian, VILCIU Irina and
SERITAN George-Calin, National University of Science and Technology POLITEHNICA
Bucharest. The unchanged [license](../../../../successors/ocv-relaxation-v1/raw/LICENSE)
declares CC BY 4.0. Raw bodies remain unchanged; our code, tables and descriptors
are derived work without author endorsement. The publisher reports dataset DOI
[10.21227/651q-8v82](https://doi.org/10.21227/651q-8v82); the IEEE landing page
was not independently retrieved. Only metadata and abstract of the related
[2025 article](https://doi.org/10.3390/batteries11050186) were read; its full
model and experimental processing are not reproduced here.

## Finite reference results

For recorded voltages V_i, define E_i = max over stored k >= i of |V_k - V_M|,
where M is the last 24-hour point. The earliest index j with E_j <= epsilon
is a retrospective, discrete descriptor. E_M = 0 guarantees eventual passage;
this does not establish asymptotic equilibrium or continuous-time settling.
Nominal minute indices are retained alongside exact printed hours and seconds.
The authored 1/5/10 mV tolerances are descriptive thresholds, not metrology.

| Tolerance (mV) | Traces | Earliest j (nominal minute) | Latest j (nominal minute) |
| --- | --- | --- | --- |
| 1 | 18 | 174 | 1406 |
| 5 | 18 | 20 | 1274 |
| 10 | 18 | 4 | 1128 |

At nominal minute 480, 10 of 18 traces are instantaneously within 1 mV of the
endpoint, but only eight have their entire stored suffix within that tolerance.
At minute 720 those counts are 12 and 11. The final nominal-hour window has
61 stored samples per trace; its largest recorded voltage range is 1.7 mV.
Neither a flat digital window nor a small endpoint difference proves equilibrium.

| Publisher battery | Nominal SOC (%) | Charge minus discharge at 24 h (mV, exact) |
| --- | --- | --- |
| BATT_001 | 20 | 13/10 |
| BATT_001 | 40 | 48/5 |
| BATT_001 | 50 | 7 |
| BATT_001 | 60 | 91/10 |
| BATT_001 | 80 | 21/10 |
| BATT_002 | 50 | 8 |
| BATT_002 | 60 | 8 |

All seven printed-data gaps are positive, spanning 1.3 to 9.6 mV. Matching
publisher labels and nominal SOC do not guarantee equal lithium inventory,
temperature, degradation or measurement offsets. These full-cell gaps therefore
do not identify intrinsic thermodynamic hysteresis, an electrode chemical
potential or parameters for the earlier bulk regular-solution model.

## Reproduction and remaining work

The [analysis](ocv-relaxation-analysis.json) and six CSV tables retain all 331
derived rows. The [independent audit](../../../../successors/ocv-relaxation-v1/results/audit.json)
uses separate Decimal token conversion, direct suffix scans, backward
last-violation detection and nested label joins; it reconstructs 31,702 source
numeric cells and all 25,938 canonical time/voltage pairs. It shares IO/Git
checks, and imports neither primary model nor study.

Twenty authored controls pass under each existing Python 3.11/3.12 runtime.
Four byte-exact study/audit replays, 12 whole-report corruption refusals and
five runtime readbacks pass. Thirteen FND artifacts and four datasets retain
units, attribution and 5,764 source-row locators; 51 structured tamper cases
are refused. Row locators and traces are not independent physical specimens.
Native checks preserve 824 pilot/main attempts, 816 independent Decimal
balances, 632 feasible/184 infeasible/zero invalid outcomes and 31 FND records.
The [owner receipt](ocv-relaxation-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/ocv-relaxation-verification.json)
record pins, tables, navigation and preservation of previous evidence and all
24 repository identities. Earlier exposed NASA-cell failures remain unchanged.

Next: independently characterized equilibrium/composition measurements,
reference and site-inventory calibration, thermal/state uncertainty and
material compatibility before fitting electrode thermodynamics or coupling
to pack energy, degradation or safety. No new primary measurements, chemistry
ranking, physical uncertainty bounds or operating authority are established.
Source export/fresh installation remain unexecuted because Storage Guard fails;
no environment installation, publication, hardware or recovered-laptop merge
was performed. The portfolio objective remains active.
