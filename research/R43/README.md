# R43 — Staged elastic service stress and loss sensitivity

**Preliminary research only. Not a construction design or code-compliance certificate.**

## Method

R43 evaluates the inherited R32 trial section at 201 stations for each 15, 20 and 25 m simple span. It varies the assumed live share (35%, 45%, 55%) and total prestress loss (15%, 20%, 25%, 30%). The live-off and maximum-sagging moving-load states are evaluated. The 43,416 fibre/station records reduce to 108 fibre summaries. Compression is positive and tension is negative. The summary records the station and live state associated with each extreme.

The calculations use the R10 elastic section properties and staged loading. Girder self-weight and wet slab act on the bare girder. Post-composite loads act on the transformed section. The Service I and III example combinations use 1.0 and 0.8 of the assumed live effect. The reported historical compression and tension reference values follow the conditions of the FHWA example. They require review against the governing edition, exposure and material properties. The slab has no prestressed-girder tension limit applied.

## Interpretation

The plot shows bottom-fibre Service III sensitivity at 45% assumed live share. At a 20% loss the sampled 25 m case reaches about -3.90 MPa, compared with a historical example tension limit of about -3.35 MPa. The 15 and 20 m trial cases remain in compression at this fibre under the same assumptions. This comparison cannot select a safe span. Actual loss, distribution, materials and exposure remain unverified.

The model assumes full, constant prestress along the member. End-region transfer and development, debonding, creep/shrinkage redistribution, construction sequence effects, fatigue and cracking are not modelled. Results at the ends are especially schematic. Elastic stresses after cracking are not physical post-cracking predictions. The loss percentages are sensitivities and are not calculated time-dependent losses. R41 strength resistance remains fixed and is not recomputed for these loss scenarios.

## Reproduce

- [Stress code](service_stress.py)
- [Summary and extrema](stress_summary.csv)
- [Figure](service_loss_sensitivity.svg)
- [Tests](test_service_stress.py)

From this folder run `python service_stress.py` and `python -m unittest test_service_stress.py`. The code reads R09 and R10 under R22. The regression test checks the 20% loss midspan stresses against R41. Install matplotlib and run `python build_figure.py` to regenerate the plot.

The historical reference is the [FHWA prestressed girder flexure example](https://www.fhwa.dot.gov/bridge/lrfd/pscus056.cfm). The governing code edition and local requirements remain unconfirmed.
