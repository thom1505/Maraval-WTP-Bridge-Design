# Maraval R53 | Locating a zero energy margin

Numerical research supplement, 30 December 2026. All flows and cross sections are hypothetical. No design flow, elevation, bridge span or regulatory approval is implied. The direct hydraulic calculation has a closed form for the threshold. The models test how a surrogate can miss it.

## Read the results without installing software

Read [the R53 manuscript](Manuscript_R53.md) in a Markdown viewer that supports mathematical expressions. The [width comparison](figures/Fig2_training_widths.png) and [roughness analysis](figures/Fig3_hydraulic_ranges.png) are also available as separate figures.

- Start with figures/Fig2_training_widths.png and figures/Fig3_hydraulic_ranges.png. Fig1 is the original grouped comparison.
- results/scores.csv gives the width errors and both directions of sign error across 36 held-out discharges. Seed 42 is the main PyCaret run for the two ensembles. Seed 0 marks deterministic interpolation, which uses no random numbers. The five seeds measure algorithm sensitivity, not independent hydrological samples.
- results/common_scores.csv measures margin errors at the same 432 original geometry and flow combinations on all four training grids. It is a different test from locating the crossing. The original run is in results/R52.
- results/by_storm.csv gives errors for each held-out group. results/midpoint_diagnostic.csv compares the fitted forest with a diagnostic using the known analytical bracket for each case. This diagnostic uses the reference answer and must never be treated as a trained competitor.
- results/hydraulic_counts.csv and hydraulic_states.csv cover the reference setting and nine separate parameter pairs. Columns m20, m25 and m30 with suffixes give the specific-energy margin in metres for each nominal opening under the stated scenarios. Prefix neg_ counts negative values, out of 108 for a given pair. Each scenario is another calculation on the same states.
- results/bracket_scores.csv and brackets.csv compare three direct sign searches for the clear opening. A threshold outside 15–30 m is flagged and excluded from error summaries. The bisection bound is a numerical interval bound. It gives no physical confidence interval.
- results/supplement_scores.csv reports a separate deterministic interpolation check at 200 new Q values, uniformly spaced at bin centres over the original range. All 36 original flows are used for fitting here. The supplemental values are simulated from the same equation and provide no independent site validation.
- design/ lists the field inputs still needed and provides blank CSV layouts. No site elevations were inferred from labels or inserted into the templates.

## Reproduce in a clean output folder

Use a 64-bit Python 3.11 environment with the packages in requirements.txt. The complete workflow was run on Linux. The Windows commands are provided for convenience. A run writes a fresh replication-... subfolder, leaving the supplied results unchanged. Extract the whole ZIP first. Use a short path with write access.

With an existing R52 environment, invoke its python executable from the folder containing run_all.py. For example in Windows PowerShell, replace the example path with the location of your R52 folder.

```powershell
& 'C:\path\to\R52\.r52env\Scripts\python.exe' .\run_all.py --workers 2
```

Alternatively double-click Run_R53.cmd on Windows with the Python launcher and Python 3.11 installed. It creates a separate environment in the extracted folder and downloads dependencies. On Linux with Python 3.11 use the following commands.

```bash
python3.11 -m venv .r53env
.r53env/bin/python -m pip install -r requirements.txt
.r53env/bin/python run_all.py --workers 2
```

Use --workers 1 on low-memory systems. The launcher generates each grid in a separate process, compares the reference and replicated CSV files and retains task logs. A difference in a replicated prediction may reflect a numerical or package change. Inspect it before relying on the results. The numeric checks use absolute and relative tolerances. The environment manifest records the actual run. Run without Python optimisation so all assertions remain enabled.

## Study design

The original 36 hydrograph peaks enter the model as Q in cubic metres per second. Each Q is combined with B = 30, 40 and 50 m, and every b in a grid. Roughness n = 0.035 and slope S = 0.005 are fixed during model fitting. Geometry is rectangular and the calculation neglects head loss at the opening. The validation groups are the twelve depth-duration pairs. Three hydrographs per pair stay together. Every grid contains the four original openings.

| Grid | Effective openings (m) | Training rows per fold |
|---|---|---:|
| U5 | 15, 20, 25, 30 | 396 |
| U2p5 | 15 to 30 every 2.5 | 693 |
| U1 | 15 to 30 every 1 | 1,584 |
| F7 | 15, 20, 25, 26.25, 27.5, 28.75, 30 | 693 |

The focused grid is an exploratory choice informed by R52. It is not an independent confirmation. B = 30 m is the only approach width used for predicted thresholds, with a fixed 25–30 m search at 1 cm increments. Each prediction must have one transition from negative to nonnegative. The three paired offsets are evaluated directly at the exact reference width plus or minus the stated offset, without rounding. Below counts a nonnegative prediction below the analytical crossing. Above counts a negative prediction above it. MAE and bias are in metres.

study.py trains PyCaret regressors at seed 42 and repeats the scikit-learn estimators at seeds 7, 19, 42, 73 and 101. The float32 training data match the PyCaret workflow. The duplicate seed 42 is a parity check and is counted once. Each model has 100 trees. Other package defaults apply. Files ending in _primary.csv include the direct interpolation comparisons. Files ending in _repeat.csv hold the five scikit-learn runs. The _splits files count width split nodes per fold. The _common files contain held-out predictions at the four original openings. verify.py checks interoperation and the original R52 scores and probes. check_dense.py carries out the 200-point numerical check. hydraulic.py solves an alternative Manning residual by Brent's method and verifies the analytical threshold through the approach Froude number. bracket.py uses equal numbers of direct sign evaluations. audit.py checks numerical identities and figure inputs. Figure scripts rebuild the charts. The seed comparisons change the model’s randomisation only.

## Input provenance

The input archive is thom1505/Maraval-WTP-Bridge-Design at commit ecf8a8a8aedee546ad877058b83442c35e06bf25. flows.csv preserves the R51 record order. The original R52 reference predictions are included for tests.

- [Simulated peak flows](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/ecf8a8a8aedee546ad877058b83442c35e06bf25/research/R51/r05_summary.csv)
- [R07 hydraulic assumptions](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/ecf8a8a8aedee546ad877058b83442c35e06bf25/revisions/R07/README.md)
- [R33 effective width convention](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/ecf8a8a8aedee546ad877058b83442c35e06bf25/research/R33/README.md)
- [R40 scenario values](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/ecf8a8a8aedee546ad877058b83442c35e06bf25/research/R40/synthetic_sensitivity.csv). R53 reuses only the nine parameter pairs and retains its own rectangular approach geometry.
- [R45 evidence review](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/ecf8a8a8aedee546ad877058b83442c35e06bf25/research/R45/README.md)
- [HEC-RAS bridge section guidance](https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.6/modeling-bridges/general-bridge-modeling-guidelines/cross-section-locations-for-bridges)
