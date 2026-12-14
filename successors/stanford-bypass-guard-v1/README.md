# Series bypass with a voltage measurement guard

Each reconstructed cell uses its archived piecewise-linear voltage
and extracted charge. A modeled channel reports V(q) + b, where
b is constant and may differ between cells in [−ε,+ε]. Both bypass
and stop-on-first compare this report with the threshold 3 + ε V.
The resulting true cutoffs range from 3 to 3 + 2ε V. Instantaneous
switching and known bus voltage are assumptions. The envelope
requires every latest cutoff to be within observed support.
[Stand-alone cell data](https://data.mendeley.com/datasets/kxsbr4x3j2/2)

For each cell the first passage at the higher cutoff is earliest,
and at 3 V it is latest, even on nonmonotone traces. At any shared
charge, the all-early active set is contained in every allowed set.
The all-late set contains every allowed set. Adding a cell raises
bus voltage by its positive voltage plus one avoided bypass drop.
Consequently bus voltage, uninterrupted service reach and work are
ordered. The all-early and all-late offset vectors attain both work
extrema for each policy separately.

For the paired work gain, credit the all-early bypass work only
after the latest stop-on-first event. Any admissible policy pair
has already diverged by that charge if the tail has positive work.
The all-late bypass work minus all-early stop-on-first work is an
upper bound. The two gain bounds can be conservative because both
policies experience the same offsets. The voltage ceiling gives
a separate zero test. Any gain requires a first bypass. For each
possible first cell the charge of that event lies between its
earliest and latest cutoff and is at most the earliest of all
latest cutoffs. On this interval, voltage just after removal is
at most the summed voltage with that one cell excluded, less its
bypass drop. Maximizing over chord knots gives the ceiling.

The 72-digit Decimal audit reads the source projection separately.
It reconstructs stage events and the two corner energies, recomputes
the voltage ceiling and checks two alternating offset patterns per
string at the registered 12 V primary arm. The experiment retains
the parent gains exactly when the offsets vanish.

The source supplies independent cell discharges. The offset widths
and bypass drops are sensitivity inputs. Switching transients,
bus measurement error, converter control and connected-pack behavior
remain open.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run_guard.py replay --freeze-sha256 <recorded-pin>
python3.12 -B audit_guard.py
```

[Protocol](protocol.json) · [Findings](../../docs/results/2026/11-26/stanford-bypass-guard-findings.md) · [Verification](../../docs/results/2026/11-26/stanford-bypass-guard-verification.json)
