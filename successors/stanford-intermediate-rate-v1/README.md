# Measured 2C discharge between the original rates

Add the 36 published 2C traces for the same 18 commercial
specimens at 5 °C and 25 °C. The [version 2 deposit](https://doi.org/10.17632/kxsbr4x3j2.2)
by Edoardo Catenaro and Simona Onori is
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The derivative extract retains the original step-5 time, terminal
voltage, current and surface temperature values. The pinned
manifest lists each workbook's release URL, size and published SHA-256.
[Experimental method](https://pmc.ncbi.nlm.nih.gov/articles/PMC7941039/)

First, test the 2C measurements against the same 3.0 V cutoff,
power floor, surface-rise limit and dwell roles as the
[1C and 3C study](../stanford-electrothermal-frontier-v1/README.md).
In any cohort, the common-rate frontier requires all six specimens
to qualify at one measured rate. Include all original sensing
corners, first-touch conventions and ineligible or censored roles.

Then check whether the arithmetic midpoint of the 1C and 3C
metrics predicts the measured 2C outcome. Predict the minimum
terminal voltage, minimum power and maximum surface rise over the
same first 60 seconds. Exact equality in a forecast margin leaves
its first-contact time unidentified. Separately compare energy to
3.0 V from the measured 2C trace against its paired energy midpoint.
Right-censored energy contributes only an observed lower bound.
These comparisons hold the commercial specimen and chamber label
fixed. The voltage, power and rise interpolation predicts summary
metrics from paired observations.

```sh
python3.12 -B intake_2c.py extract /path/to/workbook.xlsx /tmp/workbook.xlsx.csv.gz
python3.12 -B intake_2c.py join /path/to/per-workbook-extracts /tmp/step5-2c.csv.gz
python3.12 -B -m unittest discover -s tests
python3.12 -B run_intermediate.py replay --freeze-sha256 <pin>
python3.12 -B audit_intermediate.py --freeze-sha256 <pin>
```

The new rate adds measurements from the original campaign.
Cell-lot variation, variable-current control, core temperature
measurements and physical pack testing remain open.
