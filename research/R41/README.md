# R41 — Historical LRFD worked-example cross-check

**Preliminary research only. This is not a completed code design or a construction issue.**

AASHTO LRFD is the proposed reference family for discussion with the asset owner. The governing edition, local requirements and loading remain unconfirmed. This calculation adapts the historical method illustrated in the FHWA prestressed concrete design example, not a verification against the current AASHTO edition. AASHTO lists a 10th edition and errata. Obtain the governing text and review the applicable provisions before relying on any result.

## Scope

The bonded-strand rectangular-flange approximation follows the equations illustrated by FHWA under historical S5.7.3.1.1 and S5.7.3.2.2. It checks that the assumed neutral axis lies within the slab and effective prestress is at least 0.5 fpu. The assumed strand yield ratio is 0.90, and the trial flexural resistance factor is 0.90. Neither is a verified material or project criterion. The concrete stress block and k are implemented in SI units. The code stops if the rectangular assumption fails.

The midspan minimum reinforcement comparison follows the historical example's lesser of 1.2 Mcr and 1.33 Mu. Mcr uses staged elastic stresses, assumed effective prestress and a historical modulus of rupture expression. The result is conditional on the section and assumptions. The reported stress values use compression positive. The historical transfer compression, sustained compression, Service I compression and Service III tension limits are recorded for comparison. The tension limit assumes the example's exposure and tendon conditions. Actual exposure, tension reinforcement and all applicable limits require review. Service III uses 0.8 of the trial live-load effect.

The nine cases retain R32 geometry, 15, 20 and 25 m trial spans and assumed live shares of 35%, 45% and 55%. Load effects are at midspan and do not establish the governing section. No shear, fatigue, development, losses, deck, bearing, substructure or foundation acceptance is established. No governing bridge standard has been confirmed by the owner.

## Files

- [Calculation](lrfd_example_check.py)
- [Nine trial cases](lrfd_trial_checks.csv)
- [Tests](test_lrfd_example.py)

Run `python lrfd_example_check.py` and `python -m unittest test_lrfd_example.py` from this folder. The script reads the R09 and R10 code and inputs under R22. The tests check equilibrium and reproduce the FHWA example's rectangular neutral-axis depth and strand stress to rounding tolerance. They do not validate site assumptions or code compliance.

## References

- [FHWA prestressed concrete design example](https://www.fhwa.dot.gov/bridge/lrfd/pscustoc.cfm)
- [FHWA flexural stress and resistance example](https://www.fhwa.dot.gov/bridge/lrfd/pscus056.cfm)
- [FHWA strand stress calculation](https://www.fhwa.dot.gov/bridge/lrfd/pscus055.cfm)
- [AASHTO LRFD Bridge Design Specifications, 10th edition](https://store.transportation.org/Item/PublicationDetail?ID=5377)
