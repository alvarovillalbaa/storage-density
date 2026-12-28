# Initial charge offsets and GITT slope pooling

Use the 39 previously selected 0.5 mV residual windows from
the five rest-duration records in the [NMC811/graphite
dataset](https://data.mendeley.com/datasets/98thdkgp8z).
Keep all three history families. Compare the local cap with
the uncapped model. Each file gets one initial discharged-charge
offset for all its windows. The root-time full-cell voltage
slope is modeled as one function of corrected discharged charge.

For a specified maximum rate of slope variation per mAh, two
voltage-slope bands separated by gap `g` must be at least
`g / rate` apart in charge. For fixed charge coordinates these
pair conditions also suffice. The maximum of the cones
`lower_i - rate * |q - q_i|` is a Lipschitz function inside
every slope band. The baseline rate is the minimum that fits
each file on its own using all its selected windows and the
inner slope bands. Use the maximum of the five within-file
requirements and compare one, two and four times that rate.

A pair from different files forbids an open interval in their
offset difference. A disjunction search splits a violated
interval at its two endpoints. On each branch, exact
difference constraints give the least possible offset span.
Exploring in increasing order of that bound makes the first
valid span optimal. The audit independently excludes every
smaller span using a strict difference-bound system.

Linear interpolation of current between recorded samples
gives the midpoint of each inherited charge interval. At
these trapezoidal charges, the outer bands give a lower
bound and the inner bands construct an attainable upper
bound. The additional current-envelope arm permits every
intersample current path between adjacent readings. It
forbids offsets only when every possible charge separation
would be too small for that pair. Its result is a necessary
lower bound because different pairs may need incompatible
paths. For same-file pairs use the accumulated charge
interval between the two samples.

The output reports minimum relative starting offsets under a
declared common smoothness. It concerns selected, exposed
windows of one full cell. Actual absolute state of charge,
temperature dependence, causal rest effects and electrode
diffusion remain unresolved.

```sh
python3.12 -B -m unittest discover -s tests
python3.11 -B run_charge.py replay --freeze-sha256 <pin> --study-sha256 <pin>
python3.12 -B audit_charge.py --freeze-sha256 <pin> --study-sha256 <pin>
```
