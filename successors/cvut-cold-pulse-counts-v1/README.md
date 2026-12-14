# Sodium-ion pulse support versus temperature and deadline

Count completed 200 A pulses using the two subzero temperature cases
described numerically by Finsterle et al. The sodium rows describe a
4s11p pack with 1.3 Ah Hakadi cells, supplied by two distinct charging
regimes. The lead row is the authors' 15 Ah chamber benchmark.
[Article](https://doi.org/10.1007/s00706-026-03469-y) ·
[Source rows and workbook pins](source.json)

The scheduled completion time for pulse number $n$ is
$33 + 303(n-1)$ seconds from the test start. The count available by a
deadline is the smaller of the number of scheduled completion slots
and the published count at that temperature. At −15 °C each sodium
regime is bounded by zero and one complete pulse because the text
reports first-pulse failure. Preserve both alternatives.

For an authored mixture with weight $p$ on −15 °C and $1-p$ on −5 °C,
the difference in mean completed counts is affine in $p$. Apply the
calculation to both endpoints of the count envelope. This gives
strict comparisons, ties and unresolved weight intervals through
the first deadline after which the counts saturate. Scenarios are
the two observed chamber conditions. A weight is a design input
and carries no inference about their frequency.

Run `python3.12 -B study.py seal`, then
`capture --freeze-sha256 PIN` once. Reproduce with
`replay --freeze-sha256 PIN --study-sha256 HASH` and check the
frontier independently with `audit.py --freeze-sha256 PIN
--study-sha256 HASH`.
