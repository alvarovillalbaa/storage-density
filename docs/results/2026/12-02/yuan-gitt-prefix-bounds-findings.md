# How much of a GITT rest constrains its three-hour voltage?

Under monotone, slowing relaxation and a ±1 mV allowance per
reading, the three-hour voltage is constrained to within ±10 mV
of the forecast midpoint in **180 of 200 rests at one hour** and
**193 of 200 at two hours**. At 30 minutes every admitted range
covers the final reading, and each range is wider than ±10 mV.
With a ±5 mV reading allowance, even the narrowest two-hour
forecast has a halfwidth of 12.903 mV.
[Yuan and Stein archived measurements](https://zenodo.org/records/17201475) ·
[Method](../../../../successors/yuan-gitt-prefix-bounds-v1/README.md)

The archive contains 20 charging and 20 discharging rests in
each of five cell files. Each forecast uses complete one-second
observations through its cutoff. The later three-hour reading
enters only the evaluation. The range is the set of possible
endpoints across all curves with the required shape. For scoring,
it also allows measurement error in the held-out reading.

| Prefix | Covered at ±1 mV | Covered and within ±10 mV at ±1 mV | Covered at ±5 mV | Covered and within ±10 mV at ±5 mV |
|---|---:|---:|---:|---:|
| 1 min | 194 | 0 | 200 | 0 |
| 3 min | 194 | 0 | 200 | 0 |
| 10 min | 194 | 0 | 200 | 0 |
| 30 min | 194 | 0 | 200 | 0 |
| 1 h | 194 | 180 | 200 | 0 |
| 2 h | 194 | 193 | 200 | 0 |

At one hour the ±1 mV model resolves 97 charging and 83
discharging rests within the ±10 mV target. At two hours it
resolves all 100 charging rests and 93 discharging rests.
The one additional admitted discharge still needs a ±12.601 mV
halfwidth. All six exclusions at ±1 mV occur on discharge
and already appear during the first minute. The ±5 mV
allowance admits those prefixes.

One exclusion follows the full one-hour pulse at rest step 80
in file 16. The readings are 3.2049 V at 3 s, 3.2030 V at 4 s,
and 3.2080 V at 13 s. The chord between the two outer
lower bounds puts the 4 s voltage at or above 3.20421 V.
The upper reading bound there is 3.20400 V. The difference
is enough to exclude the required shape at ±1 mV.
[Per-rest results and exact witnesses](../../../../successors/yuan-gitt-prefix-bounds-v1/results/study.json)

The two reading allowances are diagnostic. Six prefix exclusions
show that the narrower allowance and the declared relaxation
shape cannot both hold at those observations. Repeated rests
share specimens and history. The tests identify neither physical
sensor accuracy nor equilibrium voltage, and the 3-hour results
remain retrospective within the same rest.
[Earlier finite-rest comparison](../11-27/yuan-gitt-rest-delay-findings.md)

The Python 3.11 replay reproduced the result bytes from a read-only
Gitless stage. The Python 3.12 audit verified 2,400 forecast roles
and 10,595,448 prefix witness checks, using the same pinned source
reader and checking the limiting chords and both endpoint curves
directly. Invalid freeze and outcome hashes were rejected.
[Verification](yuan-gitt-prefix-bounds-verification.json)

```sh
python3.12 -B tools/verify_yuan_prefix_export.py \
  --freeze-sha256 3d67f4398e043c2f75b2f19405f4d5e945da97f0cc4145483a2f6aec153e2a57 \
  --study-sha256 c4df58202095f6123ad37ab40f43d62595f0f567faa490b87e74c821bceaba90 \
  --replay-python python3.11 --audit-python python3.12
```
