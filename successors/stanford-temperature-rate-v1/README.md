# Predicting energy at the combined cold, high-rate condition

Reuse the 72 step-5 discharges of the three commercial cell models in
the [matched charge study](../stanford-matched-charge-v1/README.md).
For each cell, use reference 25 °C at 1C, cold 5 °C at 1C, and higher-rate
25 °C at 3C to predict energy at 5 °C and 3C. Use the combined-condition
trace only to score predictions. These are publisher rate labels and
chamber settings. Integrate the actual measured current to find charge.
[Source release](https://doi.org/10.17632/kxsbr4x3j2.2) ·
[Data article](https://pmc.ncbi.nlm.nih.gov/articles/PMC7941039/)

The two scalar models assume additive energy losses or multiplicative
energy retention. The curve model adds the observed voltage changes at
fixed extracted charge and lets the first crossing determine the useful
energy. The charge axis starts at the first recorded sample of each
trace. Voltage is affine between consecutive charge knots. A sum of
curves is affine on their merged knots. Its exact integral can be found
by adding the separate work integrals, avoiding repeated quadrature at
every merged knot.

The matched charge decomposition compares the predicted and observed
energy through the shorter of their crossing charges, then accounts for
the remaining energy through the longer crossing charge. An independent
effective cutoff offset of ±25 mV on each observed curve gives an
interval for the additive interaction and the multiplicative residual.
The first-crossing energy is monotone in the cutoff while positive
voltage is integrated, so the bounding cutoff endpoints enclose each
condition over the whole offset range.

Use the [frozen protocol](protocol.json) and
[verification receipt](../../docs/results/2026/11-25/stanford-temperature-rate-verification.json)
for details and the external pin.

```sh
python3.12 -B -m unittest discover -s tests
python3.12 -B run.py replay --freeze-sha256 SHA256
```
