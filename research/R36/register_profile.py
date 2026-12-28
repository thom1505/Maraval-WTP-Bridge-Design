"""Register a drawing axis to surveyed UTM control and sample a DEM.
Requires numpy, pyproj and GDAL Python bindings. Does not convert vertical datums.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import numpy as np
from osgeo import gdal
from pyproj import Transformer, CRS

gdal.UseExceptions()
HERE = Path(__file__).resolve().parent


def fit_affine(control):
    fit = [p for p in control if p["role"] == "fit"]
    check = [p for p in control if p["role"] == "check"]
    if len(fit) < 3 or not check:
        raise ValueError("Need at least 3 fit controls and 1 independent check")
    def matrix(points):
        return np.array([[p["x_pt"], p["y_pt"], 1.] for p in points], dtype=float)
    def target(points):
        return np.array([[p["easting_m"], p["northing_m"]] for p in points], dtype=float)
    a, b = matrix(fit), target(fit)
    if not np.isfinite(a).all() or not np.isfinite(b).all():
        raise ValueError("Nonfinite controls")
    coef, _, rank, _ = np.linalg.lstsq(a, b, rcond=None)
    if rank < 3 or abs(np.linalg.det(coef[:2])) < 1e-12:
        raise ValueError("Controls do not define a nondegenerate affine transform")
    def residuals(points):
        d = matrix(points) @ coef - target(points)
        return np.linalg.norm(d, axis=1)
    err = residuals(check)
    if not np.isfinite(err).all():
        raise ValueError("Nonfinite check controls")
    return coef, residuals(fit), err


def transform_point(p, coef):
    return np.array([p[0], p[1], 1.]) @ coef


def project_station(point, axis):
    lengths = np.linalg.norm(np.diff(axis, axis=0), axis=1)
    if np.any(lengths <= 0):
        raise ValueError("Repeated axis vertex")
    cum = np.r_[0., np.cumsum(lengths)]
    best = (float("inf"), 0.)
    for i, length in enumerate(lengths):
        delta = axis[i+1] - axis[i]
        t = np.clip(np.dot(point-axis[i], delta) / length**2, 0, 1)
        dist = np.linalg.norm(point - (axis[i] + t*delta))
        if dist < best[0]:
            best = (dist, cum[i]+t*length)
    return best[1], best[0]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--control", required=True, type=Path)
    p.add_argument("--dem", required=True, type=Path)
    p.add_argument("--axis", choices=["road", "river"], required=True)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--step", type=float, default=30.)
    args = p.parse_args()
    cfg = json.loads(args.control.read_text())
    if cfg.get("reviewed") is not True or cfg.get("crs") != "EPSG:32620":
        p.error("Provide reviewed control in EPSG:32620, or transform it first")
    tol = cfg.get("max_check_error_m")
    if not isinstance(tol, (float, int)) or not math.isfinite(tol) or tol <= 0:
        p.error("Set a positive reviewed check tolerance")
    if not math.isfinite(args.step) or args.step <= 0:
        p.error("Step must be positive")
    coef, fit_error, check_error = fit_affine(cfg["points"])
    if max(check_error) > tol or max(fit_error) > tol:
        p.error("Registration exceeds supplied tolerance")
    refs = json.loads((HERE.parent / "R30" / "reference_axes.json").read_text())
    axis = np.array([transform_point(v, coef) for v in refs["axes"][args.axis]])
    lengths = np.linalg.norm(np.diff(axis, axis=0), axis=1)
    if np.any(lengths <= 0):
        p.error("Degenerate axis")
    cum = np.r_[0., np.cumsum(lengths)]
    ds = gdal.Open(str(args.dem))
    if not ds or not ds.GetProjection():
        p.error("DEM requires a coordinate reference system")
    crs = CRS.from_wkt(ds.GetProjection())
    to_raster = Transformer.from_crs(32620, crs, always_xy=True)
    inv = gdal.InvGeoTransform(ds.GetGeoTransform())
    band = ds.GetRasterBand(1)
    nodata = band.GetNoDataValue()
    args.out.mkdir(parents=True, exist_ok=True)
    with (args.out / "dem_profile.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["station_m", "dem_elevation", "raster_row", "raster_col"])
        stations = list(np.arange(0., cum[-1], args.step)) + [cum[-1]]
        for s in stations:
            i = min(np.searchsorted(cum, s, side="right")-1, len(lengths)-1)
            xy = axis[i] + (s-cum[i])/lengths[i]*(axis[i+1]-axis[i])
            x, y = to_raster.transform(*xy)
            col, row = map(math.floor, gdal.ApplyGeoTransform(inv, x, y))
            z = None
            if 0 <= col < ds.RasterXSize and 0 <= row < ds.RasterYSize:
                v = float(band.ReadAsArray(col, row, 1, 1)[0, 0])
                if math.isfinite(v) and (nodata is None or v != nodata):
                    z = v
            w.writerow([f"{s:.3f}", z, row, col])
    with (HERE.parent / "R30" / f"{args.axis}_label_profile.csv").open() as f:
        labels = list(csv.DictReader(f))
    with (args.out / "drawing_label_proxies.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["label_id", "projected_station_m", "offset_m", "printed_level_m"])
        for label in labels:
            xy = transform_point([float(label["projected_x_pt"]), float(label["projected_y_pt"])], coef)
            station, offset = project_station(xy, axis)
            w.writerow([label["label_id"], f"{station:.3f}", f"{offset:.3f}", label["printed_level_m"]])
    report = {"fit_residual_m": fit_error.tolist(), "independent_check_residual_m": check_error.tolist(),
              "dem_crs": crs.to_string(), "vertical_conversion": "none",
              "warning": "Drawing label proxies and DEM may use different vertical datums. Check control coverage and raster resolution."}
    (args.out / "registration_report.json").write_text(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
