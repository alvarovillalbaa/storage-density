# Prospective new-cell voltage transfer — acquisition pending

The comparison is registered for source-labeled B0045–B0048, selected using the
previously retained NASA archive directory and a new 16 MiB transfer cap before
new payload acquisition. The frozen four-model packet is [models.json](models.json).
No model is refitted or selected. All source discharges and samples must remain.
The [protocol](protocol.json) separates relative gain, absolute voltage/energy
diagnostics, input-domain shifts and physical validity.

**Current status: preparation only.** The command environment could not resolve
the public source host; automatic policy rejected escalation. No B0045–B0048
payload has been transferred, decoded or scored. Their source temperature and
test protocol have not been inspected. Registration and authored software
controls must not be counted as new cell results or validation.

The current official [NASA catalog](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/)
links the outer archive. Its retained directory supplies sizes/offsets/CRC and
the old ETag. That ETag has not been refreshed live in this turn. Acquisition
requires exact If-Match, HTTP206, Content-Range, lengths, DEFLATE and CRC checks;
it cannot fetch the full209MB archive or silently change groups. The new raw
package must be admitted with its SHA256 before any numerical decoding.

Commands, using existing Python3.11/3.12 without installation:

```sh
python3.12 -B -m unittest discover -s successors/new-cell-transfer-v1/tests/unit
python3.12 -B successors/new-cell-transfer-v1/study.py seal
# Only in an environment where the source request is allowed:
python3.12 -B successors/new-cell-transfer-v1/acquire.py --registration-sha256 REGISTRATION
# Read source/SOURCE-README.txt and record its temperature/protocol context first.
python3.12 -B successors/new-cell-transfer-v1/study.py evaluate --registration-sha256 REGISTRATION --source-admission-sha256 SOURCE
python3.12 -B successors/new-cell-transfer-v1/study.py audit --registration-sha256 REGISTRATION --source-admission-sha256 SOURCE --study-sha256 STUDY
```

`replay` and `audit-replay` check exact bytes after real admitted data exist.
No scientific capture or replay is currently available. Do not count the
expected refusal of a missing-source request as a failed scientific study.
Exact time/voltage duplicates against all112 prior discharges and among the
new cells deny new-history acceptance. Distinct hashes do not establish an
independent lot or complete physical history. No real-source end-to-end path
or source/protocol applicability has been verified in this preparation.
If the original ETag changes, retain that refusal and register a successor
selection; do not relax this registration after seeing data.

This would be a first local numerical decode of additional source cell labels,
not a new laboratory experiment, authenticated independent lot, untouched global
holdout or physical-model qualification. NASA source rights/metrology and full
history remain unresolved. Local copies supply no redistribution permission.
