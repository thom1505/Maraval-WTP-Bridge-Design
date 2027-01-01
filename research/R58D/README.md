# R58D - Native HEC-RAS project preparation

The R58C tables can now be converted into draft HEC-RAS 1D project, geometry and steady-flow input files. The default cases are B01 (uniform control) and B02 (20 m restriction).

## Verification status

The Python generator was run against the committed R58C tables for all ten cases. It checks the expected 121 sections per case and writes the project inputs. HEC-RAS has not opened or computed these files in this environment. The files are drafts pending inspection and execution on Windows. No independent model agreement is established.

## Windows workflow

Run `research/R58D/run_windows.ps1` from a fresh clone of the repository. It creates a new output folder under your home directory and opens HEC-RAS if the previously detected executable is present. Python 3 and Git are required for the clone and generator. No Python packages are required for the generator.

1. In HEC-RAS open the generated B01 project using File > Open Project.
2. Inspect the geometry and steady flow data. Confirm SI units, 121 sections, 600 m reach, 30 m width, Manning n 0.035, discharge 108.694 m3/s and downstream known water surface 1.728632645 m relative to the synthetic datum.
3. Select Run > Steady Flow Analysis, choose subcritical flow and save a new plan. Compute and inspect messages, including any critical-depth substitutions.
4. Repeat for B02. Its restriction occupies stations 290-310 m in the Python distance coordinate, equivalent to river stations 310-290 m. Check the 20 m width there.
5. Export section results for both cases with columns `case_id,river_station,water_surface_relative_m,channel_velocity_ms,energy_grade_relative_m,channel_froude`. Use the same relative datum and SI units. Keep computation messages and record the HEC-RAS version and plan settings.
6. Run `python research/R58C/compare_hecras.py PATH_TO_EXPORT.csv` from the repository root. It writes comparison outputs into research/R58C. Review coverage and warnings before interpreting metrics.

The generator deliberately leaves plan creation and computation to HEC-RAS. Geometry may require adjustment if the installed version rejects repeated station coordinates for vertical walls. Any adjustment must be documented and applied consistently to both models before comparing results.

## Reference

B01 has zero afflux by definition. The R58C Python B02 reference gives 0.498115 m at downstream-distance station 280 m (river station 320 m). This is a synthetic model result, not a measured water level or design approval.

The input geometry is hypothetical. Equivalent input tables do not guarantee identical conveyance, loss weighting or solver behavior in HEC-RAS. Compare only matched sections and valid profiles. Unresolved Python cases have no Python profile for direct comparison.

## Files

- [Project generator](build_projects.py)
- [Windows launcher](run_windows.ps1)
- [R58C inputs and comparison tool](../R58C/README.md)

## Format references

- USACE HEC-RAS documentation https://www.hec.usace.army.mil/software/hec-ras/
- HEC-RAS file-format examples https://github.com/gpt-cmdr/ras-commander/tree/main/docs/reference

## R58E checked Windows launcher

Run `research/R58D/run_checked_windows.ps1` from a current clone in Windows PowerShell. It generates fresh B01 and B02 inputs under the home directory, checks section counts, Manning records, bank stations and the downstream boundary, and copies the B01 project path to the clipboard. Open that path in HEC-RAS and follow the steady-plan steps above.

The generator now places Manning breakpoints at the bank stations. Earlier drafts used the channel midpoint for the second station. Generate fresh projects for this revision. Static checks passed for B01–B10 in a Python environment. They do not establish HEC-RAS compatibility or hydraulic agreement. No native computation has been run as part of these checks.
