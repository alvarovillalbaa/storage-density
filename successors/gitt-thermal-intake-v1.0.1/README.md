# Raw thermal voltages and literal GITT clocks

This version admits all five paired thermal/electrical files from the
[original saved publisher object](../gitt-thermal-intake-v1/README.md).
Its 357,830 thermal rows and all 176,320 old electrical rows are preserved,
with 1,602,450 numeric cells checked. The thermal tape retains every binary64
value in hexadecimal form. Source rows are kept in order, without filtering,
offset fitting, interpolation or source code execution.

Only literal time zero coincides in each file pair. Under a hypothetical
shared origin, all electrical rows lie within the thermal span except 106
rows in the 32 minute record. Neither overlap nor equal zero authenticates a
common physical clock. Sensor top/bottom are source-declared volts, with no
conversion to heat flow, temperature, energy or entropy.

Read [protocol](protocol.json), [memo deviation](deviation.md),
[study](results/study.json), [audit](results/audit.json) and
[findings](../../docs/results/2026/11-21/gitt-thermal-findings.md).
The independent lexical exact-rational audit uses different statistics and
binary-search clock pairing. Its binary object safety profile is explicitly
shared; independent source decoding is not claimed.

Replay uses the exact pins in
`docs/results/2026/11-21/gitt-thermal-pins.json`:

```sh
python3.11 -B -m unittest discover -s successors/gitt-thermal-intake-v1.0.1/tests/unit
python3.11 -B tools/analyze_gitt_thermal.py --check
python3.12 -B tools/check_gitt_thermal.py negative --check
```

FND checks require the existing compatible `research-contracts` dependencies;
they establish local byte interchange, not scientific truth or admission by
another repository. See the [verification](../../docs/results/2026/11-21/gitt-thermal-verification.json).
There is no new measurement, holdout, physical validation, pack admission,
publication, fresh installation, hardware authority or laptop-data merge.
