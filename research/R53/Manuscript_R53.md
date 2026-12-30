# Can hydraulic models locate a bridge opening’s energy threshold? A numerical study for Maraval, Trinidad

*Maraval water treatment plant access bridge · R53 research note · Manuscript draft · 30 December 2026*

# Abstract

Can a model reproduce the sign of an energy margin at every trial opening and still misplace the width at which the sign changes? We tested two tree ensembles and interpolation methods against an analytical contraction equation using 36 simulated peak flows grouped into 12 storm scenarios. Both ensembles classified all 432 original cases correctly. Yet for a 30 m approach, Random Forest returned one crossing width, 27.51 m, for all 36 flows. Reducing the training interval from 5 to 2.5 m increased its mean absolute width error from 0.422 to 0.866 m. A 1 m interval reduced it to 0.227 m. With seven training widths, concentrating trials around the original crossing region reduced median Extra Trees error across five seeds from 0.127 to 0.071 m. The benefit depended on where the crossing lay. Under nine alternative roughness and slope combinations, only 90 of 324 cases for the 30 m approach retained a crossing in the original 25–30 m interval. These numerical results support checking the search interval before refining it and reporting errors on both sides of the threshold. The study does not establish a design opening at Maraval.

**Keywords**  Specific energy, bridge hydraulics, surrogate modelling, grouped validation, PyCaret, Trinidad and Tobago

# 1. Research question

A bridge opening can give a negative calculated energy margin at one width and a positive margin at the next. If the two widths are 5 m apart, correctly classifying both leaves most of that interval unresolved. The engineering question that motivates this study is how to choose the next trial width.

Fraehr et al. (2024) examined extrapolation in flood inundation surrogates. Structural reliability studies have addressed a related problem by concentrating evaluations near a change of sign in a performance function (Echard et al., 2011). Moustapha et al. (2022) distinguish the choice of surrogate from the rules for sampling and stopping. These distinctions matter here because an opening-width error can arise from the model, the spacing of training points or the method used to find a crossing.

We use an idealised equation with a known solution to measure these effects separately. First, does accurate classification at fixed openings transfer to widths near the crossing? Second, when the number of trials is fixed, does it help to concentrate them near the expected crossing? Third, how often does that region still contain the crossing when the hydraulic assumptions change? The study compares numerical methods. It assigns no failure probabilities to the simulated cases.

# 2. Methods

## Simulated flows and geometry

The [archived Maraval peak-flow table](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/ecf8a8a8aedee546ad877058b83442c35e06bf25/research/R51/r05_summary.csv) provides 36 hypothetical flows from 46.44 to 750.71 m³/s. Four rainfall depths (100, 150, 200 and 250 mm) and three durations (60, 120 and 360 minutes) define 12 storm groups. Each group contains three runoff curve numbers, approximately 78.13, 81.01 and 85.38. We crossed each peak flow with three rectangular approach widths, B = 30, 40 and 50 m, and four effective opening widths, b = 15, 20, 25 and 30 m. This produced 432 numerical cases. The flows have no assigned return periods.

## Reference calculation

For each discharge Q and approach width B, we solved Manning’s uniform-flow equation for depth y by bisection. We set the roughness coefficient n to 0.035, the slope S to 0.005 and gravitational acceleration g to 9.81 m/s². The rectangular approach has area By and wetted perimeter B + 2y.

$$
Q=\frac{By}{n}\left(\frac{By}{B+2y}\right)^{2/3}S^{1/2}
$$

The calculation fixes the approach depth, assumes a common bed elevation, takes the velocity correction coefficient as one and neglects losses through the opening. The specific-energy margin M is the approach energy E less the minimum energy at the opening. Here b* denotes the width at which M equals zero.

$$
E=y+\frac{Q^2}{2gB^2y^2},\qquad M(b)=E-\frac{3}{2}\left(\frac{Q^2}{g b^2}\right)^{1/3}
$$

$$
b_*=\frac{Q}{\sqrt{g}\,(2E/3)^{3/2}}
$$

A negative margin means the assumed approach energy falls short of the minimum required at the opening. How far the upstream water surface would rise is a separate question that this calculation leaves open.

## Validation and comparison methods

In the original experiment, each of 12 folds withheld one rainfall depth–duration pair, including all three flows and their 36 geometry cases. The remaining 396 cases formed the training set. Predictors were Q, B and b. We used PyCaret 3.3.2 to fit Extra Trees (Geurts et al., 2006) and Random Forest (Breiman, 2001) with 100 trees each, seed 42 and no automated model selection. We recorded one prediction per held-out case. This split tests unseen discharges at familiar approach widths.

The first comparison method interpolated linearly in Q for each geometry and held the nearest endpoint outside the training range. The second extended the slope of the nearest two flows beyond each end. For each method we estimated intermediate opening margins both by linear interpolation in b and by linear interpolation in the transformed coordinate b raised to the power −2/3. We call the end-slope method with the transformed coordinate the combined method.

Under the reference assumptions, only the 30 m approach contained a crossing between 25 and 30 m. For each of its 36 flows we searched that interval in 0.01 m increments. We required a single change from negative to nonnegative and took the first nonnegative width. Errors are estimates minus the analytical width. We also evaluated the sign directly at 0.10, 0.25 and 0.50 m on each side of the analytical crossing, giving 72 checks per offset. These reference locations were withheld from model fitting.

## Training width experiment

We kept the same storm groups and tested four layouts between 15 and 30 m. Uniform grids with 5, 2.5 and 1 m spacing contained 4, 7 and 16 widths respectively. A second seven-width grid placed trials at 15, 20, 25, 26.25, 27.5, 28.75 and 30 m. Both seven-width layouts supplied 693 training cases per fold. The focused layout was chosen after studying the original results, so this comparison is exploratory.

We compared the grids at the same 432 original cases and the same 36 threshold locations. We repeated both ensembles with scikit-learn 1.4.2 at seeds 7, 19, 42, 73 and 101. The seed 42 run checked agreement with PyCaret and counts once in each five-seed summary. We used 32-bit floating-point training data for these fits. Variation over seeds describes sensitivity to model randomisation.

For a separate interpolation check, we fitted each grid using all 36 flows. We then evaluated 200 new discharges at the centres of equal intervals spanning the original flow range. This changes the distribution of test flows while retaining the same governing equation.

## Hydraulic sensitivity and direct search

The [original hydraulic assumptions](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/ecf8a8a8aedee546ad877058b83442c35e06bf25/revisions/R07/README.md) define the reference case. We also crossed three roughness values (0.030, 0.045 and 0.060) with three slopes (0.001, 0.003 and 0.006) from the [earlier sensitivity study](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/ecf8a8a8aedee546ad877058b83442c35e06bf25/research/R40/synthetic_sensitivity.csv). We retained the rectangular geometry and recalculated normal depth for each of 36 flows and three approach widths. The resulting 972 alternative states exclude the 108 reference states. We did not apply the trained trees to the alternative states because n and S were absent from their predictors.

For the trial opening we also applied the [project’s geometric screening convention](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/ecf8a8a8aedee546ad877058b83442c35e06bf25/research/R33/README.md). The effective width equals the clear width multiplied by the unblocked fraction and the cosine of the skew from perpendicular. We compared a clear opening, 20% blockage alone and 20% blockage with 30° skew. These scenarios alter effective area without modelling the additional energy losses associated with debris.

We tested a separate search using direct evaluations of the margin at the specified flow and geometry. The first two evaluations were at 15 and 30 m. If both signs agreed, the case was flagged outside that interval. Otherwise we used five more evaluations at either the uniform interior widths, the focused interior widths or successive midpoints of the remaining sign-changing interval. Each method returned the midpoint of its final interval. We used the analytical solution to score the result, outside the search routine. The comparison holds the number of evaluations fixed and uses only signs to locate the crossing.

# 3. Results

## The original openings concealed the change of sign

Only 36 of 432 reference margins were nonnegative. All 36 occurred at the same geometry, B = 30 m and b = 30 m. Each of the other 11 geometries gave a negative margin at every flow. A rule based on geometry alone could therefore match every reference sign at these openings. Both ensembles did so.

**Table 1. Mean absolute error in the specific-energy margin (m)**

| Method | All 432 | In range (360) | Outside (72) |
|---|---:|---:|---:|
| Endpoint hold | 0.03782 | 0.00259 | 0.21398 |
| End-slope extension | 0.00419 | 0.00259 | 0.01218 |
| Extra Trees | 0.04239 | 0.00807 | 0.21398 |
| Random Forest | 0.08968 | 0.05971 | 0.23951 |

Range refers to the discharge limits of the training fold. The 72 out-of-range cases came from just two rainfall groups, 100 mm over 360 minutes and 250 mm over 60 minutes. They accounted for 84.1% of the total absolute margin error for Extra Trees. This concentration limits what can be inferred about other extreme flows.

## The predicted thresholds differed between methods

The analytical width varied from 25.963 to 27.711 m for B = 30 m. **With 5 m training spacing, Random Forest returned 27.51 m at every flow.** Extra Trees returned 16 distinct widths and had lower mean absolute width error than Random Forest in nine of the 12 storm groups. The constant Random Forest result concerns the first nonnegative grid width. Its predicted margins varied.

![Errors in the estimated opening width across 36 peak flows](figures/Fig1_original_errors.png)

*Figure 1. Estimated threshold width minus analytical width for the 30 m approach. Positive errors place the crossing too far to the right on the width axis. The shaded band shows the ±0.25 m test interval. It has no design significance. Each panel includes 36 cases, some of which overlap. Source data come from the R52 replication.*

**Table 2. Threshold errors and sign disagreements at paired offsets**

| Method | Width MAE (m) | ±0.10 m | ±0.25 m | ±0.50 m |
|---|---:|---:|---:|---:|
| Extra Trees | 0.1811 | 21 | 10 | 3 |
| Random Forest | 0.4218 | 31 | 16 | 11 |
| Endpoint hold | 0.2249 | 36 | 3 | 3 |
| End-slope extension | 0.1855 | 36 | 0 | 0 |
| Hold with transformed width | 0.0444 | 3 | 3 | 1 |
| Combined | 0.0066 | 0 | 0 | 0 |

Width MAE averages the absolute error over 36 flows. Each of the final three columns counts disagreements out of 72 checks. The probes share flows and storm groups, so their counts describe these cases rather than independent event probabilities.

At ±0.25 m, Extra Trees reported a nonnegative margin three times below the reference threshold and a negative margin seven times above it. All three errors below the threshold occurred in the 150 mm, 60 minute group. Random Forest made all 16 errors above the threshold. Reporting totals alone would conceal this difference.

For example, at 371.19 m³/s the analytical threshold was 27.578 m. Extra Trees put the crossing at 27.28 m. At a width 0.25 m below the analytical threshold, it predicted a positive margin of 0.0060 m. The combined method placed the crossing at 27.58 m.

## Why the forest returned one width

In all 1,200 Random Forest trees across the original 12 folds, at least one node split at 27.50 m. The only split values for opening width were 17.50, 22.50 and 27.50 m. These values coincide with the midpoints of successive training widths, consistent with the [scikit-learn 1.4.2 split calculation](https://github.com/scikit-learn/scikit-learn/blob/1.4.2/sklearn/tree/_splitter.pyx#L481-L489). For every held-out flow the predicted margin was negative at 27.50 m and nonnegative at 27.51 m. The extra centimetre came from the search increment.

We tested a constant prediction at the midpoint of the 25–30 m interval as a diagnostic after seeing the ensemble results. This simple 27.50 m rule gave a width MAE of 0.4201 m, close to the 0.4218 m for Random Forest. It made the same number of sign errors at all three offsets. This comparison is exploratory.

We also removed the 0.01 m search increment for the combined method. For predicted margins at 25 and 30 m, the continuous estimate follows from interpolation in the transformed width coordinate.

$$
t=\frac{-\widehat M(25)}{\widehat M(30)-\widehat M(25)},\qquad \widehat b_*=\left[(1-t)25^{-2/3}+t\,30^{-2/3}\right]^{-3/2}
$$

The continuous solution reduced mean absolute error from 6.64 to 4.05 mm and mean signed error from +5.47 to +0.36 mm. Rounding each continuous estimate up to the next centimetre reproduced all 36 grid estimates. The smaller errors quantify agreement with the synthetic equation and give no measure of survey or field accuracy.

## What changed when the openings moved

All four training grids gave zero sign errors for both tree models on the original 432 cases. The estimated crossings told a different story. Halving the spacing to 2.5 m introduced a training width at 27.5 m. Random Forest then reported either 26.26 m (21 flows) or 28.76 m (15 flows). These are the first centimetre marks above the two adjacent midpoints, 26.25 and 28.75 m. A finer grid had moved the available splits away from many of the true crossings.

![Predicted versus analytical crossing widths for four training grids](figures/Fig2_training_widths.png)

*Figure 2. Predicted and analytical thresholds at the 30 m approach for the same 36 held-out flows, seed 42. Each square or circle represents one estimate. Horizontal bands show where multiple flows received the same width. The dashed line marks exact agreement.*

**Table 3. Width error by training layout and method**

| Training layout | Extra Trees (m) | Random Forest (m) | Linear (m) | Combined (m) |
|---|---:|---:|---:|---:|
| 5 m, 4 widths | 0.1811 | 0.4218 | 0.1855 | 0.0066 |
| 2.5 m, 7 widths | 0.1357 | 0.8658 | 0.0277 | 0.0066 |
| 1 m, 16 widths | 0.0793 | 0.2269 | 0.0110 | 0.0066 |
| Focused, 7 widths | 0.0710 | 0.4083 | 0.0132 | 0.0066 |

Entries are mean absolute errors over 36 flows at seed 42. Both interpolation methods extend the nearest end slope in discharge. Linear uses the opening width directly. Combined uses its inverse two-thirds power. At ±0.25 m, Random Forest made 16, 34, 13 and 27 sign errors out of 72 in table order. The corresponding Extra Trees counts were 10, 3, 3 and 3.

**Table 4. Sensitivity to the random seed**

| Training layout | Extra Trees (m) | Random Forest (m) |
|---|---:|---:|
| 5 m | 0.330 [0.181–0.546] | 0.422 [0.422–0.422] |
| 2.5 m | 0.127 [0.079–0.139] | 0.866 [0.866–0.866] |
| 1 m | 0.074 [0.053–0.087] | 0.227 [0.227–0.227] |
| Focused | 0.071 [0.062–0.099] | 0.408 [0.408–0.422] |

Each cell gives the median of five MAEs and the observed minimum and maximum in brackets. The focused layout reduced Extra Trees error relative to uniform 2.5 m spacing for four seeds. At seed 101 the focused layout increased error from 0.079 to 0.099 m. At seed 42 the focused layout improved the mean error of both ensembles, but three Extra Trees errors above the crossing persisted at ±0.25 m.

The separate 200-discharge check reproduced the increase in Random Forest error at 2.5 m spacing. Median MAE was 0.260 m at 5 m, 0.998 m at 2.5 m and 0.176 m at 1 m. Median Extra Trees error was 0.054 m for the uniform seven-width grid and 0.027 m for the focused grid. These values quantify interpolation in a different set of synthetic flows.

## How often the interval contained a crossing

The reference settings placed all 36 crossings for the 30 m approach inside 25–30 m. Across the nine alternative parameter pairs, only 90 of 324 crossings for that approach lay in the same interval. The remaining 234 fell below it. For example, with n = 0.045 and S = 0.003, the crossing moved from 18.87 to 20.37 m across the 36 flows. At the trial width of 20 m, 21 of those flows gave negative margins.

![Effect of roughness and slope on the energy threshold for a 30 m approach](figures/Fig3_hydraulic_ranges.png)

*Figure 3. Minimum and maximum analytical threshold over 36 flows at B = 30 m. The bold row gives the reference assumptions. The green band is the interval used for the original width search. The last column counts negative energy margins for the clear 20 m opening, out of 36 per row.*

Across all three approach widths, 108 of the 972 alternative states had a crossing below 15 m and 309 had one above 30 m. The remaining 555 permitted a direct comparison of all three searches. We kept the 417 outside cases visible because assigning either endpoint to them would hide a coverage problem.

**Table 5. Direct searches using at most seven evaluations per state**

| Sampling rule | Mean absolute error (m) | Maximum error (m) | Errors over 0.25 m |
|---|---:|---:|---:|
| Seven uniform widths | 0.664 | 1.249 | 431 |
| Seven focused widths | 0.838 | 2.495 | 411 |
| Five bisections after endpoint checks | 0.114 | 0.234 | 0 |

Each row covers the same 555 bracketed alternative states. The 417 outside cases stopped after two evaluations, so each rule used 4,719 evaluations in total. For a continuous increasing margin, five halvings reduce the 15 m interval to 0.46875 m. Its midpoint must lie within 0.234375 m of the crossing. This is an arithmetic bound under the stated assumptions. It is unrelated to a design tolerance or the uncertainty of real water levels.

# 4. Discussion

## What the sampling experiment explains

Two methods can agree at every original opening and behave differently in between. End-slope extension and the combined method share the same predictions at the original widths. Yet the former missed 36 of 72 signs at ±0.10 m and the latter missed none. The difference comes from the width coordinate. At fixed Q and B, the reference margin is a straight line in b raised to the power −2/3. The combined method uses this relationship explicitly. Its result measures the benefit of knowing the governing equation in advance.

Random Forest offers a second example. The 5 m grid happened to put a split close to many true crossings. Sampling at 27.5 m moved the neighbouring split locations and increased the number of sign disagreements. For the two coarsest grids, placing a split at the midpoint of the interval containing the analytical root reproduced all 36 forest crossing estimates at each seed, after applying the centimetre search rule. This retrospective diagnostic uses the reference answer. It explains the observed pattern without claiming that other data sets must behave the same way.

The focused layout is useful only when the region of interest has already been located. A direct search could check that region if additional model evaluations are affordable. Table 5 uses the margin at the flow under investigation, while Tables 3 and 4 use models trained on other flows. Their errors address different questions. Direct evaluation of the analytical expression remains the simplest way to locate the threshold in this particular problem.

## Implications for the Maraval crossing

The 20 m trial opening had a negative margin in all 108 reference states. In the 972 alternative states the count was 699 with a clear opening, 842 with 20% blockage and 864 with 20% blockage and 30° skew. These are counts over selected assumptions. They cannot be read as flood frequencies. A deeper approach can increase the calculated energy available while reducing clearance beneath a deck. A positive margin alone cannot resolve that trade-off.

The [survey evidence review](https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/ecf8a8a8aedee546ad877058b83442c35e06bf25/research/R45/README.md) records a reported mean sea level reference but leaves the benchmark tie and river-bed sections unconfirmed. The available evidence does not establish the trial opening, soffit level or flood stage. The model omits contraction and expansion losses, downstream controls, backwater, pressure flow and overtopping. Its calculated widths cannot be adopted as structural spans.

For the next site comparison, locate sections at the fully expanded downstream reach, near the downstream and upstream embankments and at the fully effective upstream approach. Extend the surveyed reach to examine boundary effects, following the US Army Corps of Engineers’ bridge guidance. Tie the bed, banks, low chord and road crest to the same benchmark. Compare existing and proposed layouts under matched flows and downstream stages. Report upstream water-level change and minimum clearance separately.

Werner (2004) showed why validation data that extend beyond a single gauge matter for spatial flood modelling. At Maraval, independent water levels or surveyed high-water marks would allow a separate check on predicted stages. No site hydraulic simulation or validation against measured floods was performed here.

# 5. Conclusion

The two tree ensembles classified every original case correctly, yet both misplaced crossings between sampled widths. Halving the training interval increased Random Forest error in this experiment. At the same sampling cost, moving seven trials towards the anticipated crossing improved median performance for both ensembles. Changing roughness and slope then displaced many crossings outside the original search interval. A defensible numerical comparison should report interval coverage, error in the crossing and the direction of sign errors together.

# Data and reproducibility

The 36 flows match the R51 archive at commit `ecf8a8a8aedee546ad877058b83442c35e06bf25`. The original R52 summary scores agreed to the displayed precision on Windows (Python 3.11.9) and Linux (Python 3.11.18). R53 used Linux with PyCaret 3.3.2 and scikit-learn 1.4.2. The original predictions and threshold probes were reproduced before comparing layouts. The separate replication agreed with the supplied CSV results within the specified numerical tolerances.

The R53 research supplement contains the scenario inputs, grouped predictions, split diagnostics, sensitivity runs, plots and scripts. The procedure records unresolved intervals separately. No public archival identifier has been assigned to this revision.

# References

Breiman, L. (2001). [Random Forests](https://link.springer.com/article/10.1023/A:1010933404324). *Machine Learning*, 45, 5–32.

Echard, B., Gayton, N., & Lemaire, M. (2011). [AK-MCS: An active learning reliability method combining Kriging and Monte Carlo Simulation](https://www.sciencedirect.com/science/article/pii/S0167473011000038). *Structural Safety*, 33(2), 145–154.

Fraehr, N., Wang, Q. J., Wu, W., & Nathan, R. (2024). [Assessment of surrogate models for flood inundation: The physics-guided LSG model vs. state-of-the-art machine learning models](https://www.sciencedirect.com/science/article/pii/S0043135424001027). *Water Research*, 252, 121202. DOI 10.1016/j.watres.2024.121202.

Geurts, P., Ernst, D., & Wehenkel, L. (2006). [Extremely randomized trees](https://link.springer.com/article/10.1007/s10994-006-6226-1). *Machine Learning*, 63, 3–42.

Moustapha, M., Marelli, S., & Sudret, B. (2022). [Active learning for structural reliability: Survey, general framework and benchmark](https://www.sciencedirect.com/science/article/pii/S0167473021000965). *Structural Safety*, 96, 102174.

PyCaret. [Version 3.3.2](https://pypi.org/project/pycaret/3.3.2/). Python Package Index.

US Army Corps of Engineers, Hydrologic Engineering Center. [Bridge hydraulic computations](https://www.hec.usace.army.mil/confluence/rasdocs/rasum/latest/entering-and-editing-geometric-data/bridges-and-culverts/bridge-hydraulic-computations). *HEC-RAS User’s Manual*.

US Army Corps of Engineers, Hydrologic Engineering Center. [Cross section locations for bridges](https://www.hec.usace.army.mil/confluence/rasdocs/ras1dtechref/6.6/modeling-bridges/general-bridge-modeling-guidelines/cross-section-locations-for-bridges). *HEC-RAS Hydraulic Reference Manual*, version 6.6.

Werner, M. G. F. (2004). [A comparison of flood extent modelling approaches through constraining uncertainties on gauge data](https://hess.copernicus.org/articles/8/1141/2004/). *Hydrology and Earth System Sciences*, 8, 1141–1152.


