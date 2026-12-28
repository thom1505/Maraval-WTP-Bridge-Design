# R38 — Moving Maraval flood concept

This is an **illustrative animation**, not a HEC-RAS simulation, flood forecast or engineering flood map. It uses the supplied georeferenced context map and Copernicus GLO-30 surface elevations. No hydraulic equations, observed flood hydrograph, surveyed river bed, bridge hydraulics or calibration are included.

## What moves

The blue overlay expands and contracts as an arbitrary offset changes from −3.0 to +1.5 m relative to a smoothed DEM-derived reference along a traced river. Cells must connect to the mapped river at the display-grid resolution. The overlay is a simplified terrain-threshold illustration. It does not establish actual flood extent or depth. White streaks move along the traced river at an assumed direction and display speed. They are not measured or computed flow velocities.

The source terrain has approximately 30 m spacing. It is bilinearly sampled onto a roughly 6 m display grid, which adds no survey detail. The terrain may include vegetation and structures. No conversion to the survey MSL reference is applied. The map and tracing are approximate. This animation is unsuitable for safety, bridge clearance or design decisions.

## Files

- [MP4 animation](Maraval_R38_Flood_Concept.mp4)
- [Looping GIF](Maraval_R38_Flood_Loop.gif)
- [Poster](flood_poster.png)
- [Terrain preparation](prepare_terrain.py)
- [Animation renderer](animate_flood.py)

## Reproduce

Use the original user-supplied `MaravalWTP_Dec26_261209_093616(2).pdf` and the [Copernicus source GeoTIFF](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N10_00_W062_00_DEM/Copernicus_DSM_COG_10_N10_00_W062_00_DEM.tif). The preparation script checks both SHA-256 hashes. It requires GDAL Python bindings, pyproj, NumPy and SciPy.

    python prepare_terrain.py --context "context.pdf" --dem source.tif --out terrain.npz
    gdal_translate -of PNG "context.pdf" context.png
    python animate_flood.py --terrain terrain.npz --context-image context.png

The context image must be the GDAL-rendered 2100 × 1275 page. The renderer requires Pillow and ffmpeg with libx264. The GIF was made from the MP4 using ffmpeg with an 800-pixel width, 8 fps and a shortened loop. The source PDF and terrain tile are not included in the repository.

## Next step

For a hydraulic animation, build and run a calibrated HEC-RAS 2D or coupled 1D/2D model using surveyed channel and floodplain terrain, a documented common datum, design inflow hydrographs, downstream conditions, roughness and bridge geometry. Review observed high-water marks and sensitivity to mesh and time step before publishing flood depths or velocities.

[Official HEC-RAS 2D tutorial](https://www.hec.usace.army.mil/confluence/rasdocs/hgt/latest/tutorials/2d-unsteady-flow/2d-model-development-and-refinement)

## Attribution

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
