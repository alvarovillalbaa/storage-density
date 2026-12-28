# Quarter-window current differences in the Hakadi archive

The [half-window frontier](../hakadi-charge-count-frontier-v1/README.md)
matches current averaged over each five-second half while reaching the
TalTech terminal power floor. This study keeps that condition and asks
whether any such pair also agrees across four shorter windows.

If two equal-length quarters sum to an exactly matching half, their
current differences are negatives of one another. We intersect the
ranges for the two quarter differences after negating the second.
The distance of the resulting range from zero bounds the mismatch in
that half. Taking the larger bound from the two halves bounds the
worst quarter. Each bound holds over the full candidate start box.

For an upper witness, both start times vary continuously with the
same full-window current on invertible pieces. Opposite signs of
the first-half difference at the endpoints certify an exact match
within the bracket. Quadratic quarter ranges bound the discrepancy
throughout its support, where the summed lower terminal power
still reaches the floor. Results strictly above zero exclude exact
four-quarter agreement within the stated archive model.

```sh
python3.12 -B successors/hakadi-charge-quarter-window-v1/run_quarters.py replay --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
python3.12 -B successors/hakadi-charge-quarter-window-v1/run_quarters.py audit --freeze-sha256 FREEZE_PIN --study-sha256 STUDY_PIN
```
