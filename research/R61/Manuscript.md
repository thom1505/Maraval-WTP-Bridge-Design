# Recovering an idealised bridge-opening threshold under parameter shift

A synthetic methods study motivated by the Maraval WTP access bridge, Trinidad

Working manuscript. Author names, affiliations and target journal remain to be confirmed.

## Abstract

A lossless rectangular-channel energy equation gives an analytical opening threshold, but surrogate predictions can change when hydraulic assumptions change. We evaluated random forest, extra trees and interpolation against analytical thresholds in 12 grouped synthetic flow scenarios. On 35 commonly resolved nominal trials, mean absolute threshold errors were 0.00635 m for combined interpolation, 0.167 m for extra trees and 0.390 m for random forest. An exploratory transfer test varied Manning roughness and slope jointly. Parameter-specific interpolation gave mean absolute errors of 0.0255 m for interior parameter pairs and 0.0259 m for exterior pairs. The interpolation recalculates training margins using the governing equation, so it has access to information unavailable to the fixed tree models. In a separate comparison of two schematic standard-step profiles with saved HEC-RAS output, alternative loss rules reduced the restricted-case discrepancy without establishing the cause of the original mismatch. No measured flood levels or surveyed hydraulic sections were available for independent validation.

## 1. Introduction

The Maraval River provides a local motivation for examining what a numerical opening threshold can establish when field information is limited. Phillip and colleagues mapped water-quality sampling locations and land use in the watershed. Martin, Ellis and Delpesh studied residents' perceptions of multiple hazards. Khan and Cooper described mitigation at Princess Elizabeth Centre following the June 2011 flood. These studies provide context and do not establish flood stage or discharge at the WTP crossing.

A Ministry of Works and Transport submission describes DHI hydrological and hydraulic work on the Maraval and St Ann's basins and recommends additional monitoring. The underlying model and event observations were not available for this study. The question here is how well methods recover an idealised threshold under grouped flow holdout and parameter shifts. The exercise does not determine the adequacy of the proposed bridge.

## 2. Methods

For rectangular approach width B, depth y, area A = By and hydraulic radius R = A/(B + 2y), the uniform-flow relation is Q = A R^(2/3) S^(1/2)/n. Specific energy is E = y + (Q/A)^2/(2g), with g = 9.81 m/s². At opening width b, the lossless minimum specific energy is 1.5[(Q/b)^2/g]^(1/3). The margin is the difference between E and this minimum. The analytical equality width is Q/[sqrt(g)(2E/3)^(3/2)]. A nonnegative margin is a mathematical condition for this idealisation. It omits transition losses, debris, bridge geometry and freeboard.

The nominal experiment uses 36 hypothetical flows in 12 depth-duration groups, three approach widths of 30, 40 and 50 m, and four openings of 15, 20, 25 and 30 m. Each leave-one-group-out fold uses 396 training and 36 test rows. PyCaret 3.3.2 fits 100-tree random forest and extra-trees models with seed 42 and no hyperparameter selection. Inputs are Q, B and b. Thresholds are evaluated at B = 30 m on a 25–30 m grid at 0.01 m intervals. A unique negative-to-nonnegative crossing is required.

The R53-style combined baseline interpolates training margins in Q at each opening, with linear extrapolation at flow-range edges, then interpolates in negative b^(-2/3). The latter is the known functional dependence of the margin. The nominal width interpolation uses the 25–30 m portion of the training grid. An analytical threshold is also directly available under the assumptions.

## 3. Parameter transfer

The exploratory test varies n and S jointly. Augmented trees train on the four corner pairs from n = 0.03 or 0.06 and S = 0.001 or 0.006. Five remaining pairs on the 3 × 3 grid form the interior test. Four additional pairs, (0.075, 0.003), (0.045, 0.009), (0.075, 0.009) and (0.025, 0.0008), form the exterior test. Here interior means within the rectangular parameter bounds, including its edges. The held-out flow group is excluded at every parameter pair.

Fixed models use only the nominal n = 0.035 and S = 0.005. Augmented trees also receive n and S. Fixed combined interpolation uses nominal training margins. Adaptive combined interpolation recalculates training margins at the requested n and S before interpolating. It therefore uses the governing equation at the test parameters. The held-out Q is excluded from those training margins. Direct analytical evaluation remains the exact reference.

Thresholds are searched from 5 to 60 m in 0.05 m increments. A trial is unresolved if it lacks a unique negative-to-nonnegative crossing on this grid. Separate probes at 0.10, 0.25 and 0.50 m on each side of the analytical threshold measure false-safe and false-unsafe signs. These probes are diagnostic and are not training data. Threshold MAE is calculated only for resolved trials, so resolution counts must accompany comparisons.

## 4. Native profile comparison

Saved HEC-RAS outputs for B01 and B02 were matched to 121 Python sections per case. B01 has a constant 30 m width. B02 narrows to 20 m between synthetic stations 290 and 310 m. Both use approximately 108.694 m³/s and a prescribed downstream water surface of 1.728633 m in a relative datum. The sections are schematic and contain no surveyed bridge structure.

The Python standard-step calculation combines the energy difference, friction loss and a transition term. We reconstructed adjacent-section balances from recorded native energy, velocity, alpha, friction slope and conveyance. We also re-solved the Python profiles using arithmetic or average-conveyance friction and either a width-based or velocity-head-sign transition coefficient. These are diagnostic alternatives. They do not establish the native solver's internal choices. A second boundary sensitivity uses the recorded native downstream water surface.

## 5. Results

The nominal combined baseline resolved 36 of 36 thresholds. Energy interpolation resolved 35 of 36, while both tree models resolved 36 of 36. On the 35 common trials, threshold MAE was 0.00635 m for combined interpolation, 0.173 m for energy interpolation, 0.167 m for extra trees and 0.390 m for random forest. The comparison is conditional on a narrow synthetic grid and shared resolved cases.

In the transfer test, adaptive interpolation resolved all 180 interior and 144 exterior trials. Its MAE was 0.0255 and 0.0259 m respectively. Fixed models had errors above 7 m on average in both domains. Augmented extra trees resolved 106/180 interior and 106/144 exterior trials, with MAEs of 2.53 and 1.49 m. Augmented random forest resolved 72/180 and 108/144, with MAEs of 5.53 and 2.86 m. These errors describe resolved subsets and cannot be interpreted as a common-support ranking. At 0.10 m below the threshold, augmented extra trees gave 171 false-safe signs among 180 interior trials and 108 among 144 exterior trials. Adaptive interpolation gave none at the three tested offsets. These counts include unresolved threshold trials.

The original B01 and B02 water-surface MAEs against native output were 0.000339 and 0.0195 m. For B02, replacing the width rule with a velocity-head-sign rule reduced MAE to 0.00248 m with arithmetic friction. Adding average-conveyance friction reduced it to 0.00143 m. Average conveyance with the width rule gave 0.0224 m. The maximum absolute error for the combined alternative was approximately 0.0100 m. The same changes did not materially improve B01. Using the recorded downstream boundary did not remove the original B02 discrepancy.

## 6. Satellite context and limitations

The R54 mapped river trace and terrain transects are approximate. A 20 m line at the mapped crossing intersects two GLO-30 cells with a 2.34 m difference in surface height. This is a raster-resolution observation, not an estimate of bed elevation or survey error. The maps use a local coordinate frame and do not assign flow direction. The synthetic profiles are not registered to the satellite surface.

All flow scenarios and parameter shifts are hypothetical. Group holdout prevents direct reuse of the same flow group in training, but the tests share a deterministic generating equation. Tree settings and parameter ranges are exploratory. Adaptive interpolation benefits from explicit knowledge of the equation, and its small residual error depends partly on flow interpolation and grid spacing. The two native profiles are correlated model outputs, not independent observations. Differences in native output precision and energy conventions limit the residual reconstruction.

## 7. Conclusions and next evidence

For this idealised problem, the combined interpolation baseline is more accurate than the tested tree models on common nominal trials. The parameter-transfer experiment shows the importance of specifying which methods can use the governing equation at new parameter values. It does not demonstrate real-world predictive skill. The native-profile sensitivity narrows the numerical investigation but leaves the exact cause of the discrepancy unverified.

A site assessment needs surveyed bed, banks, floodplain, road and bridge low-chord elevations on a common vertical datum; upstream and downstream sections; defensible discharge and boundary conditions; and independent stage observations where available. Survey control, flood levels, scour and structural checks remain outstanding. Further work should test realistic geometries, losses and independent events before making design or generalisation claims.

## Figure captions

Figure 1. Nominal threshold MAE on 35 common resolved trials. Logarithmic horizontal scale. Combined interpolation follows the R53 approach.

Figure 2. Python minus native water-surface elevation at the specified boundary for B01 and B02. Shading marks the restricted reach. The two panels use different vertical scales.

Figure 3. Parameter-transfer threshold MAE among resolved trials. Labels give resolved/attempted counts. Interior pairs include the parameter-box edges. Adaptive interpolation uses the governing equation at the requested parameters.

Figure 4. Reconstructed B02 adjacent-section energy residuals for alternative friction averages using a velocity-head-sign transition rule. Residuals are diagnostic and depend on recorded output conventions.

Map 1. Approximate mapped river, road and terrain transects in the R54 local coordinate frame. Transects are not surveyed hydraulic sections.

Map 2. GLO-30 surface cells at the mapped crossing and the central 20 m scale test. The test does not locate abutments. Surface heights use EGM2008.

## References

Phillip, D. A. T., et al. (2008). Relative importance of the various environmental sources of Cryptosporidium oocysts in three watersheds. Journal of Water and Health, 6(1), 23–34. https://doi.org/10.2166/wh.2007.016

Martin, H., Ellis, M., and Delpesh, C. (2016). Risk perception in a multi-hazard environment: A case study of Maraval, Trinidad. West Indian Journal of Engineering, 39(1), 32–43. https://sta.uwi.edu/eng/wije/vol3901_jul2016/documents/Abs05_v39n1p32-43HMartin-Jul2016.pdf

Khan, F., and Cooper, V. (2014). Impact flooding at Princess Elizabeth Centre and mitigation measures implemented. Journal of the Association of Professional Engineers of Trinidad and Tobago, 42(2), 38. Conference abstract. https://www.apett.org/wp-content/uploads/2024/05/JAPETT_v42n2_2014-Oct.pdf

Ministry of Works and Transport (2023). Response to the inquiry on climate change, appendix pp. 16–17. https://www.ttparliament.org/wp-content/uploads/2022/01/Additional-Information-submitted-by-MOWT-re-Climate-Change-Inquiry.pdf

Maraval WTP Bridge Design project. R53 numerical study and R58C/R58F synthetic profiles. https://github.com/thom1505/Maraval-WTP-Bridge-Design/tree/main/research

PyCaret project. Documentation, version 3.3.2. https://www.pycaret.org/en/stable/

US Army Corps of Engineers. HEC-RAS Hydraulic Reference Manual, version 6.5. https://www.hec.usace.army.mil/software/hec-ras/documentation/HEC-RAS_Hydraulic_Reference_Manual_v6.5.pdf

Copernicus DEM. Product description and licence. https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM
