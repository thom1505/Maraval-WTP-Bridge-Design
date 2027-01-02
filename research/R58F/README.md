# R58F synthetic cut-line repair

The R58E B01 computation reported an error determining XS cut lines. This revision supplies explicit schematic XY cut lines for each section and uses a river name within the HEC-RAS 16-character limit consistently in geometry and flow files. These are plausible fixes for the reported error. The exact native cause has not been confirmed.

## Run on Windows

Run `research/R58F/run_checked_windows.ps1` from a current clone in Windows PowerShell. Python 3 and Git are required. The script writes fresh B01 and B02 projects under your home directory and copies the B01 project path to the clipboard. It does not run HEC-RAS.

Open B01 using File > Open Project. Create a steady flow plan using R58C geometry and R58C steady flow. Select Subcritical. Check Q = 108.694 m3/s and downstream known water surface = 1.728633 m in the synthetic datum. Compute and retain the full computation messages. Repeat for B02 after B01 succeeds.

The XY coordinates are schematic metres for this synthetic benchmark, not surveyed or georeferenced Maraval coordinates. Do not use them for mapping or design approval. No native HEC-RAS execution has been verified in this environment. Static checks cover section counts, cut lines, bank stations, roughness and downstream stage. Review the geometry and output warnings in HEC-RAS before comparing results with R58C.
