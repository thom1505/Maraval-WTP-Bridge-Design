"""Approximate context-georeferenced terrain samples for Layout2 axes.
The single anchor, grid-north orientation and PDF scale are assumptions.
Requires GDAL, numpy and pyproj. Outputs no absolute coordinates.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from osgeo import gdal
from pyproj import CRS, Transformer
from pyproj.transformer import TransformerGroup

gdal.UseExceptions()
HERE = Path(__file__).resolve().parent


def crossing(a, b):
    for p, p2 in zip(a, a[1:]):
        for q, q2 in zip(b, b[1:]):
            v, w = p2-p, q2-q
            mat = np.column_stack((v, -w))
            if abs(np.linalg.det(mat)) < 1e-12:
                continue
            t, u = np.linalg.solve(mat, q-p)
            if 0 <= t <= 1 and 0 <= u <= 1:
                return p + t*v
    raise ValueError("Drawing axes do not intersect")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--context", type=Path, required=True)
    p.add_argument("--dem", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    expected = {
        args.context: "31a5c00d77185c761ea3c46743c369702ae2626602de7c797f667cb9318132be",
        args.dem: "d3767db031118a6eeb62e3af5592a657f852f6ec52e4590a4ddbf6c6a7073820",
    }
    for path, digest in expected.items():
        h = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        if h.hexdigest() != digest:
            p.error("Source checksum differs from the documented R37 input")
    trace = json.loads((HERE / "context_trace.json").read_text())
    refs = json.loads((HERE.parent / "R30/reference_axes.json").read_text())
    ctx = gdal.Open(str(args.context))
    if not ctx or not ctx.GetProjection() or not ctx.GetGeoTransform(can_return_null=True):
        p.error("Context PDF must contain georeferencing")
    if [ctx.RasterXSize, ctx.RasterYSize] != trace["render_size_px"]:
        p.error("Context raster dimensions differ from trace")
    crs = CRS.from_wkt(ctx.GetProjection())
    horizontal = crs.sub_crs_list[0] if crs.is_compound else crs
    if horizontal.to_epsg() != 2067:
        p.error("Expected Naparima 1955 / UTM zone 20N in context PDF")
    group = TransformerGroup(horizontal, 4326, always_xy=True, allow_ballpark=False)
    if not group.transformers:
        p.error("No horizontal datum transformation available")
    to_geo = group.transformers[0]
    dem = gdal.Open(str(args.dem))
    if not dem or not dem.GetProjection():
        p.error("DEM must be georeferenced")
    to_dem = Transformer.from_crs(4326, CRS.from_wkt(dem.GetProjection()), always_xy=True)
    inv = gdal.InvGeoTransform(dem.GetGeoTransform())
    gt = ctx.GetGeoTransform()
    # The bridge symbol midpoint on the georeferenced context map.
    e, n = gdal.ApplyGeoTransform(gt, *trace["bridge_symbol_anchor_px"])
    axes = {k: np.array(v, dtype=float) for k, v in refs["axes"].items()}
    anchor = crossing(axes["road"], axes["river"])
    scale = refs["metres_per_point"]
    band = dem.GetRasterBand(1)
    nodata = band.GetNoDataValue()
    args.out.mkdir(parents=True, exist_ok=True)
    report = {"horizontal_context_crs": horizontal.to_string(),
              "horizontal_operation": to_geo.description,
              "operation_accuracy_m": to_geo.accuracy,
              "registration": "single approximate map anchor, assumed grid north and drawing scale",
              "vertical_conversion": "none",
              "warning": "No surveyed tie or independent registration check. DEM is a coarse surface model."}
    for name, pts in axes.items():
        delta = pts - anchor
        xy = np.column_stack((e + delta[:, 0]*scale, n - delta[:, 1]*scale))
        lens = np.linalg.norm(np.diff(xy, axis=0), axis=1)
        cum = np.r_[0., np.cumsum(lens)]
        stations = list(np.arange(0., cum[-1], 10.)) + [cum[-1]]
        cells = {}
        with (args.out / f"{name}_dem_profile.csv").open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["drawing_axis_station_m", "dem_surface_m_egm2008", "sample_cell_id"])
            for s in stations:
                i = min(np.searchsorted(cum, s, side="right")-1, len(lens)-1)
                pos = xy[i] + (s-cum[i])/lens[i]*(xy[i+1]-xy[i])
                lon, lat = to_geo.transform(*pos)
                x, y = to_dem.transform(lon, lat)
                col, row = map(math.floor, gdal.ApplyGeoTransform(inv, x, y))
                z = None
                cell = ""
                if 0 <= col < dem.RasterXSize and 0 <= row < dem.RasterYSize:
                    v = float(band.ReadAsArray(col, row, 1, 1)[0, 0])
                    if math.isfinite(v) and (nodata is None or v != nodata):
                        z = round(v, 3)
                        cell = cells.setdefault((row, col), len(cells))
                w.writerow([f"{s:.3f}", z, cell])
        report[name + "_unique_cells"] = len(cells)
    (args.out / "registration_report.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
