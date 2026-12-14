# Exact Hakadi charge count frontier

The [previous exact scan](../hakadi-charge-quarter-exact-v1/README.md)
excluded the two counts above each half-window minimum. This version
extends the search through 120 parallel two-cell strings. All four
voltage caps and the fixed TalTech terminal power requirement carry
forward.

The weakest pair power requirement gives a common search domain.
Within it, an interval sweep joins the two trace families on one
quarter mean and screens the other means with outward-rounded current
ranges, then exact intervals. Every isolated algebraic match is tested
at all voltage caps that contain both full windows. A lower-rank
match is checked within the cap-clipped pieces using the predecessor's
bounded subdivision, with explicit unresolved outcomes.

The result reports the last count excluded from below and the first
count with a verified witness. Their agreement at adjacent counts
establishes a minimum within the archive model. The same count can
serve a smaller power requirement by monotonicity at fixed voltage.

```sh
python3.12 -B successors/hakadi-charge-quarter-frontier-v1/run_frontier.py replay --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
python3.12 -B successors/hakadi-charge-quarter-frontier-v1/run_frontier.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
