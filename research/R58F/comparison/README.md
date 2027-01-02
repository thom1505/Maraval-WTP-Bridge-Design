# Maraval R58F comparison

The PDF and CSV files compare the uploaded B01 and B02 HEC-RAS 7.0.2 plan results with the R58C Python reference. All 121 sections per case were matched by river station. Differences are HEC-RAS minus Python. Froude is derived from HEC-RAS channel velocity and hydraulic depth with g = 9.81 m/s².

Input archive SHA-256: 72bf0ac63a498ed8c98d83320a7af0e4abc4af7444e4d769a72bfd99ae3c12f0

Reference: https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/cd3e947f3ba1f5478743e226ea3699e296c3071e/research/R58C/python_reference_profiles.csv

## Reproduce

Install Python 3, numpy, h5py, matplotlib and reportlab. From this folder, with the original uploaded ZIP available, run

    python compare_r58f.py PATH_TO_RESULTS.zip reference_B01_B02.csv data
    python sensitivity.py data/section_comparison.csv
    python make_report.py data reproduced_report.pdf

The report generator contains text specific to this snapshot. Review the narrative before using it with other inputs. The comparison script checks plan regime, SI units, section order, geometry, roughness and loss coefficients. The sensitivity script is an exploratory rectangular-channel solver and is not HEC-RAS.

## Interpretation

B01 is a uniform control. B02 is an idealised 20 m restriction. The saved HEC-RAS plans specify subcritical flow. The HEC-RAS outputs report completion. The control is close, while the restricted case has larger differences. Sensitivity tests suggest loss formulation matters. They do not establish the cause of all discrepancies.

## Methods

USACE HEC-RAS Hydraulic Reference Manual, Friction Loss Evaluation:
https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.5/theoretical-basis-for-one-dimensional-and-two-dimensional-hydrodynamic-calculations/1d-steady-flow-water-surface-profiles/friction-loss-evaluation

USACE HEC-RAS User's Manual, Performing a Steady Flow Analysis:
https://www.hec.usace.army.mil/confluence/rasdocs/rasum/6.5/performing-a-steady-flow-analysis

This synthetic benchmark does not establish field validation or bridge design adequacy.
