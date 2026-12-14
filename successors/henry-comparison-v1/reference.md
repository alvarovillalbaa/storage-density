# Published Henry correlation and matched PR limit

The source is [IAPWS G7-04](https://iapws.org/technical-guidance/release/HenGuide),
September2004, obtained from its [official download](https://iapws.org/technical-guidance/release/HenGuide.download).
The [raw PDF](sources/HenGuide.pdf) and [factual transcription](iapws-card.json)
are pinned. Local rendered pages2,3,6,8 were visually inspected against text.
The cover permits reproduction with IAPWS attribution. The linked2003 journal
article could not be fetched and is not treated as read.

The guide defines kH=f_solute/x_solute in the infinite-dilution limit at the
pure-solvent saturation boundary. Equations3/4 and Tables1/2 provide the H2O
pressure and H2/O2 correlations. Table6's printed values are ln(kH/1GPa).
Table5's high-temperature ln-fit RMS values are not confidence intervals.
Only fitted temperature ranges are admitted. The card retains exactly these
selected coefficients and public checks, without a bulk source-data claim.

## Comparison derived for this successor

At each source saturation pressure, compute the PR pure-water dense root and
the trace-solute fugacity coefficients. Because f_i=x_i*P*phi_i,
`kH_i(PR)=P*exp(lnphi_i at x_water=1)` without an ideal-vapor approximation.
For pure-water a_w,b_w and a_iw=(1-k_iw)*sqrt(a_i*a_w), the infinite-dilution
closed expression is

```
lnphi_i = (b_i/b_w)*(Z-1) - ln(Z-B)
          - A/(2*sqrt(2)*B)*(2*a_iw/a_w-b_i/b_w)
            * ln[(Z+(1+sqrt(2))*B)/(Z+(1-sqrt(2))*B)]
```

The independent route differentiates the frozen extensive residual Helmholtz
function with respect to an absent solute amount and uses separately isolated
physical-volume roots. Positive finite trace amounts approaching zero provide
an additional limit check. This verifies the derived implementation, while
the external correlation comparison assesses model disagreement on a narrowly
matched observable. No coefficient is fitted or selected from those differences.

This kernel explicitly extends pressure to12.5MPa solely for500..600K Henry
calculations; predecessor domains/captures stay immutable. Imposing IAPWS water
saturation need not make the PR dense and dilute water fugacities equal. That
offset is recorded. A forced ratio of gas fugacities on those PR branches is
therefore not exported as an equilibrium distribution constant. We also do not
move the saturation-only reference to arbitrary3/5MPa or turn infinite dilution
into validation of the earlier finite-concentration phase compositions.

The unretuned seven interaction cards remain authored sensitivities. The20%
reference screen is descriptive, and normalizing a log error by published RMS
does not create a statistical z-score. Raw experimental observations, measured
parameter uncertainty, joint finite-composition validation and operating
qualification remain separate evidence requirements.
