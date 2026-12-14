# NASA discharge intake 1.0.1

This exploratory intake acquires released NASA PCoE histories for source-labeled
cells B0025/B0026 and audits their recorded voltage, current and temperature.
It preserves the earlier measured-voltage duplicate finding and all hypothetical
pack studies. No pack, chemistry, temperature model or lifetime is calibrated.

The original [acquisition plan](../nasa-discharge-intake-v1/README.md) could not
acquire its selected package within the unchanged 16 MiB cap. This
[successor plan](acquisition-plan.json) selected a smaller equivalent-scope
package before reading any measured values. The
[acquisition receipt](acquisition.json) binds exact HTTP ranges, archive ETag,
CRC and source hashes. The complete outer archive was not downloaded. Two other
cell files inside the retained package are not parsed or analyzed.

The primary [NASA catalog](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/)
attributes the dataset to B. Saha and K. Goebel (2007), NASA Ames Research Center.
The unchanged [package README](source/SOURCE-README.txt) supplies its test and
channel metadata. The [portal](https://data.nasa.gov/dataset/li-ion-battery-aging-datasets)
does not specify a license. This is a local research copy; no redistribution
right or creator endorsement is inferred.

The [protocol](protocol.json) freezes source selection, parser, all discharge
coverage and three separate integration endpoints before numerical evaluation.
All source operations remain in sequence. Complete voltage/time and multichannel
duplicate checks retain repetitions without removing them. Invalid traces are
reported rather than silently repaired. The
[derivation and limits](reference.md) explain sample-linear charge/energy,
first-crossing cutoffs, explicit current signs and the unresolved Capacity label.

Offline commands from this directory, using an existing Python 3.11+ interpreter:

```sh
python3 -B -m unittest discover -s tests/unit
python3 -B study.py seal
python3 -B study.py capture --freeze-sha256 FREEZE
python3 -B study.py audit --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B study.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

The [first report](results/study.json) and
[independent numerical audit](results/independent.json) are written exclusively.
Replays verify external hashes and complete bytes. Postseal changes require a
successor and retained first outcomes. [Development](development.json) uses
distinct artificial binary and analytic fixtures. [Deviations](deviation.json)
retain resource selection and preseal schema-only inspection.

The MAT5 tree parser and source metadata remain trusted. Independent native-array
numeric decoding and Decimal Simpson checks supply narrower implementation
evidence; no independently implemented full MATLAB reader is executed. Quality
inspection exposes both proposed partition roles, so neither is an untouched
confirmatory holdout. Sensor uncertainty, source-capacity semantics, interpolation
error and earlier physical cell history remain unresolved. No hardware or
operating authority follows. Source export/fresh install remain storage-gated.
