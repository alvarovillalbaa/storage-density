# Seed correction after the first stationary-candidate capture

The immutable v1 freeze is
`ca8adfad38c56a8df57415d90a63bf5221a5ec2fc9fdd0bd6a3cfd2c45fbc591`.
Its first study is
`1bfca30c8d5d0191341e07289d678a2e1123d15757d285a042f510a680abfe4f`;
its first independent audit is
`2a09e98bf0834ebbaeeadca788792cc1f6d6acf507aa6e9fbfb85cfc3ee60ef3`.
The audit remains **FAIL**, with seven retained primary seed failures and
14 independently checked candidates. All seven failures occur at 500 K/5 MPa
and bulk extent0.99, across the interaction cards. Wilson K initially predicts
no interior Rachford–Rice bracket. This is failure to initialize that algorithm,
not evidence of absent two-phase equilibrium.

Version1.0.1 changes only initial K contrast: when F(0)<=0, double superunit K;
when F(1)>=0, halve subunit K, for at most40 expansions. All final fugacity,
Gibbs, exact-conservation and numerical gates remain identical. The independent
minimizer and audit source are byte-identical. New pseudo-fixtures exercise
both liquid-rich and vapor-rich failed seed brackets before the new seal.
The same21 physical inputs and diagnostic grids are reused. This is a
corrective numerical replay of exposed cases, not an independent confirmation.
All v1 source, first claims, output and failed audit are preserved and bound
by the successor source contract. No global phase certificate is introduced.
