# Simultaneous core and surface intervals at other plotted thresholds

This exploratory calculation follows the predeclared 30 °C
comparison. It preserves that outcome and uses the same three
panels, 14 displayed excursions per cell, positional padding
and error assumptions. For each jointly legible column, any
temperature strictly between its upper surface bound and its
lower core bound distinguishes the sensors. Unite those open
intervals over each display cycle. A shared endpoint remains a
gap when no other open interval covers it.

This yields the observed threshold ranges under each error
assumption and the number of witnessed cycles at one-degree
anchors. The audit also reports the largest single-column
lower bound on core-minus-surface temperature. These are
display-derived comparisons of published experimental curves.

```sh
python3.12 -B analyze.py replay --freeze-sha256 <pin>
python3.12 -B analyze.py audit --freeze-sha256 <pin>
```
