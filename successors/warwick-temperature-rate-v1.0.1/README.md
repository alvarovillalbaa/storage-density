# Cold energy retention in the Warwick LG M50 campaign

The previous study compared cold and high-rate discharges within the
same cell. The Warwick archive independently measures four LG M50
cells at 1C and four different LG M50 cells at 2C. Each cell is
reused across 0, 10 and 25 °C chamber setpoints. Compare how much
energy each keeps when cooled. [Warwick archive](https://zenodo.org/records/4864437) · [Experimental method](https://doi.org/10.1016/j.electacta.2021.138524) · [Earlier study](../stanford-interaction-attribution-v1/README.md)

At each voltage threshold, integrate measured discharge current and
terminal power from the first loaded sample through the first
crossing. With time-linear current and voltage, partial charge is
quadratic and partial work is cubic on each sampled interval. The
audit computes both independently using Simpson's rule and midpoint
current. The original strict clock check refused tied timestamps.
This version preserves their file order with zero elapsed time, and
requires coincident program time and differences no larger than one
mV and one mA. [First attempt](../warwick-temperature-rate-v1/results/failure.json)

The cold energy forecast multiplies a 2C cell's measured
warm energy by the cold-to-warm energy ratio from one 1C cell. Repeat
over all 16 possible donor and target pairings and report target-level
means. Both cohorts share the cell model and differ in identity.

For each pair, factor energy into delivered charge and charge-weighted
mean voltage. Transferring both factors is equivalent to transferring
energy. Average the two orders of substituting the predicted factors
for observed factors. Then compare the two signed contributions.
Within-cycle offset ranges take the exact extrema at the four roles'
independent cutoff endpoints. A second range permits either published
cycle in each role. That preserves disagreement between repeats, and
the unavailable second warm discharge of cell 796 remains absent.

Provide the published ZIP to replay. The manifest pins the complete
release and each of the 24 input members. No copies of the original
archive are required in the research checkout.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --archive /path/to/published.zip --freeze-sha256 <recorded-pin>
python3.12 -B audit.py /path/to/published.zip
```

[Protocol](protocol.json) · [Source manifest](source-manifest.json) · [Findings](../../docs/results/2026/11-25/warwick-temperature-rate-findings.md) · [Verification](../../docs/results/2026/11-25/warwick-temperature-rate-verification.json)
