# Charge agreement within a ten-second Hakadi window

The [equal-mean study](../hakadi-charge-matched-mean-v1/README.md)
matches charge accumulated over the full ten-second window. This
successor also asks how closely the two five-second halves can
agree while the combined power reaches the 80-string TalTech floor.
Once the full-window currents agree, the two half-window differences
have the same magnitude.

The study keeps each archived phase and the common voltage cap.
It bounds mean power and both time averages on each start interval.
The gap between two first-half ranges is a lower bound on mismatch.
A full-window current in the overlap is attained in both intervals.
If their combined lower power bound meets the floor, the largest
endpoint difference is a conservative achieved discrepancy.

When both complete-window means vary strictly monotonically, their
inverse starts vary continuously with the common mean. Opposite
certified signs of the first-half discrepancy at two common mean
values prove exact half-window agreement somewhere between them.
Agreement at a bracket endpoint also provides an attaining witness.
This keeps the independent time starts under the same cap.

```sh
python3.12 -B successors/hakadi-charge-half-window-v1/run_half_window.py seal
python3.12 -B successors/hakadi-charge-half-window-v1/run_half_window.py capture --freeze-sha256 FREEZE_PIN
python3.12 -B successors/hakadi-charge-half-window-v1/run_half_window.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
