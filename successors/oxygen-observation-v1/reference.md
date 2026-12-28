# Published oxygen means and an unresolved comparison boundary

[Cramer1982,RI8706](https://stacks.cdc.gov/view/cdc/201794) is retained as a
[public-domain source](sources/Cramer1982-RI8706.pdf). Table5,printedp8/PDFp16,
contains26 Water-block experimental means of modified Henry constant in MPa,
along with nominal Celsius temperature and total reactor pressure in MPa.
The other salt-solution columns and smoothed Table11 are not imported.
The [source audit](source-audit.json) binds visually checked pages and verifies
the official CDC SHA512. No raw replicate measurements are reconstructed.

The method and theory on printedpp4-5/PDFpp12-13 estimate vapor composition
from total pressure minus water vapor pressure. They use Lewis-Randall ideal
vapor-solution behavior and a generalized-chart pure-gas fugacity coefficient.
Thus the reported quantity is `k=phi_g_pure(T,P)*(P-Pwater(T))/x_g`.
The source does not supply measured vapor compositions or row-level raw
extraction records needed to redo that reduction. A printed mean must not be
relabelled as an exact liquid infinite-dilution observation.

[Fernandez-Prini,Alvarez,Harvey2003](https://www.nist.gov/system/files/documents/mml/acmd/fluids_modeling/Harvey-831840.pdf)
is now accessible through NIST;the [local reference copy](sources/Harvey2003.pdf)
replaces no earlier access-failure record. Table1,p906 and the reference list
identify this source family:15 considered and13 accepted oxygen points.
Individual Table5 fit membership remains unresolved. Section2 states that
temperatures were converted to ITS-90,sometimes by inferring the original
scale from publication date. This stage performs only nominal C+273.15 unit
conversion and makes no temperature-scale equivalence claim.

The [earlier Henry kernel](../henry-comparison-v1/reference.md) computes
`kH_PR(T,P)=P*exp(lnphi_O2 at x_water=1)` on the pure-water dense branch.
It is evaluated here at the reported total pressure without changing its
500..600K/12.5MPa computational domain or any interaction parameter. The same
temperature's IAPWS saturation pressure supplies a separately labelled model
pressure-effect comparison. Moving the pressure does not reconstruct the
source vapor reduction or correct finite concentration.

Only rows25/26 lie within that kernel:nominal513.85K at6.7MPa and561.15K
at12.3MPa,with reported means2.940GPa and1.350GPa. Their signed PR/reference
differences are conditional diagnostics. They are not a measured accuracy
estimate,an independent holdout or validation of prior finite-phase candidates.
No model coefficient is fitted. Cards that change an inactive pair duplicate
oxygen predictions and do not add observations.

Four corners use the source-listed maximum reactor-temperature/pressure errors
of2C and0.068MPa. Other source errors,print rounding and unknown correlations
remain outside that set. The listed5.8% estimated experimental error and fit
scatter are not converted to a pointwise confidence interval. Corner minima
and maxima are evaluations,not a proof of extrema between corners.

The independent calculation uses physical-volume root isolation and derivatives
of extensive residual Helmholtz energy. Finite trace fractions on the zero
interaction card check the liquid limit. This verifies numerical implementation;
it cannot resolve missing experimental reduction information. Raw replicates,
source processing inputs,traceable temperature scale and a separate validation
family remain necessary before calibrated mixture or storage/device claims.
