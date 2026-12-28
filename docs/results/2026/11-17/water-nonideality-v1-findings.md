# Water-only departure from the IF97 ideal part

All nine registered states completed without failure. The separate rational
Taylor-jet reconstruction passed 509 numerical, metadata and structural checks.
The [first primary report](../../../../successors/water-nonideality-v1/results/study.json)
and [first independent report](../../../../successors/water-nonideality-v1/results/independent.json)
replayed byte for byte on existing Python 3.12.14 and 3.11.16 runtimes. The
[verification receipt](water-nonideality-v1-verification.json) binds the source,
development checks, first outputs and replay evidence.

This is a water-only, mass-specific reference computation using
[IAPWS R7-97(2012)](https://iapws.org/public/documents/UWTF-/IF97-Rev.pdf).
Its departure compares the full Region2 equation with its own ideal part at
the same temperature, pressure, gas constant and reference convention. It
does not compare absolute IF97 values with NIST formation-reference values.

| T (K) | p (MPa) | Z | Volume departure from its ideal part (%) | h residual (kJ/kg) |
|---:|---:|---:|---:|---:|
|500|0.01|0.9995922900|−0.0407710|−0.3720170|
|500|0.1|0.9958957891|−0.4104211|−3.7539652|
|500|1|0.9560749656|−4.3925034|−41.0627334|
|700|0.01|0.9998882469|−0.0111753|−0.1395190|
|700|0.1|0.9988815822|−0.1118418|−1.3964813|
|700|1|0.9887242652|−1.1275735|−14.0983719|
|1000|0.01|0.9999743612|−0.0025639|−0.0543095|
|1000|0.1|0.9997435826|−0.0256417|−0.5432058|
|1000|1|0.9974329910|−0.2567009|−5.4430232|

The largest absolute Z departure within these nine states is at 500 K/1 MPa:
the equation gives 4.3925034% lower specific volume than its own ideal part,
with residual g=−9.7613786 kJ/kg and h=−41.0627334 kJ/kg. The
[complete descriptive summary](water-nonideality-derived-summary.json) retains
all nine values and source hashes. Selecting the largest difference after
capture is descriptive; it is not a preregistered physical-success threshold.
A volume departure is not a reaction-energy or device-efficiency error.

The implementation preserves source R=0.461526 kJ/(kg K), the source's triple-point
reference and stable Region2 coefficients. It rejects liquid/two-phase,
metastable and unsupported temperature/pressure states, including an explicitly
declared numerical band around calculated phase boundaries. It does not infer
phase quality, mixture composition or permission for physical operation.

Before capture, 12 files were sealed. Public program-verification fixtures
supplied 22 displayed-rounding checks: 18 Table 15 property cells, 3 saturation
pressures and 1 B23 point. Development verification passed 15 primary test methods,
31 mocked driver checks and 97 independent authored checks on both runtimes;
the independent official-point comparison passed 162 checks on each. These are
software checks, not independent measured specimens. The largest absolute
registered numerical discrepancy was 4.471e−66 in the compared unit-specific
quantities, below the prospective 1e−55 mixed absolute/relative gate. Neither
number is a physical error estimate or a shared dimensionless accuracy metric.

Two study driver integration gaps were found and corrected before sealing:
source-URL metadata equality and retention of JSON-safe invalid returned
proposals. The earlier 29-check driver receipt remains alongside the final
31-check receipt. No first scientific output was replaced or retried.

The optional FND-01 envelope passed in the existing 3.12 environment, with raw
payload binding, exact envelope replay and three tamper refusals. It verifies
envelope integrity only. The base 3.11 runtime still lacks jsonschema/referencing;
its optional envelope check was not run. No dependencies were installed.

The previous pack study, JANAF reference, Shomate producer and propulsion
consumer remain separate. Hydrogen/oxygen nonideality, coherent chemical and
R/mass reference alignment, complete reaction accounting, empirical uncertainty,
device performance and installed storage remain open. A future consumer needs
an explicit versioned contract before combining references. No source export,
fresh installation, Git publication or recovered-laptop integration is claimed.
