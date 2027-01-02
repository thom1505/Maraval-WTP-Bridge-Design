"""Check R54 derived profiles against the original Copernicus GLO-30 tile.

Requires GDAL Python bindings, NumPy and pyproj. No absolute coordinates are
written. This checks internal raster consistency, not independent survey control.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
from osgeo import gdal
from pyproj import CRS
from pyproj.enums import TransformDirection
from pyproj.transformer import TransformerGroup

EXPECTED = "d3767db031118a6eeb62e3af5592a657f852f6ec52e4590a4ddbf6c6a7073820"


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def cell_index(label):
    col, row = map(int, label.split("-"))
    return col - 1, row - 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dem", type=Path, required=True)
    parser.add_argument("--r54", type=Path, default=Path(__file__).resolve().parents[1] / "R54")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    gdal.UseExceptions()
    if digest(args.dem) != EXPECTED:
        raise ValueError("Source raster checksum mismatch")
    meta = json.loads((args.r54 / "data/method.json").read_text())
    if meta["source_sha256"] != EXPECTED:
        raise ValueError("R54 source checksum mismatch")
    ds = gdal.Open(str(args.dem))
    if CRS.from_wkt(ds.GetProjection()).to_epsg() != 4326:
        raise ValueError("Expected WGS84 raster")
    gt = ds.GetGeoTransform()
    inv = gdal.InvGeoTransform(gt)
    band = ds.GetRasterBand(1)
    tile = band.ReadAsArray()
    mesh = read_csv(args.r54 / "data/cell_footprints.csv")
    if len(mesh) != 33 * 33 or len({r["cell"] for r in mesh}) != len(mesh):
        raise ValueError("Unexpected mesh dimensions")
    expected = {cell_index(r["cell"]): float(r["surface_m"]) for r in mesh}
    if set(expected) != {(x,y) for x in range(33) for y in range(33)}:
        raise ValueError("Incomplete mesh")

    # Find the unique tile window by matching rounded values. No absolute
    # indices or coordinates are included in the output.
    z0 = expected[(0, 0)]
    ys, xs = np.where(np.abs(tile.astype(np.float64) - z0) <= 0.000501)
    anchors = [(0,0),(32,0),(0,32),(32,32),(16,16),(8,24),(24,8)]
    candidates = [(int(x),int(y)) for x,y in zip(xs,ys)
                  if x+33 <= ds.RasterXSize and y+33 <= ds.RasterYSize
                  and all(abs(float(tile[y+v,x+u])-expected[(u,v)]) <= 0.000501
                          for u,v in anchors)]
    candidates = [(x,y) for x,y in candidates
                  if all(abs(float(tile[y+v,x+u])-z) <= 0.000501
                         for (u,v),z in expected.items())]
    if len(candidates) != 1:
        raise ValueError(f"Expected one matching raster window, found {len(candidates)}")
    x0,y0 = candidates[0]
    errors = [abs(float(tile[y0+v,x0+u])-z) for (u,v),z in expected.items()]

    transforms = TransformerGroup(2067,4326,always_xy=True,allow_ballpark=False).transformers
    trans = next((t for t in transforms if "Naparima 1955 to WGS 84 (2)" in t.description), None)
    if trans is None:
        raise ValueError("Required coordinate operation unavailable")

    def projected(col, row):
        lon = gt[0]+gt[1]*col+gt[2]*row
        lat = gt[3]+gt[4]*col+gt[5]*row
        return np.array(trans.transform(lon,lat,direction=TransformDirection.INVERSE))

    corners = [(0,0),(1,0),(1,1),(0,1)]
    origins = []
    for r in mesh:
        u,v = cell_index(r["cell"])
        for i,(du,dv) in enumerate(corners):
            origins.append(projected(x0+u+du,y0+v+dv) -
                           [float(r[f"x{i}"]),float(r[f"y{i}"])])
    origin = np.median(np.asarray(origins),axis=0)
    corner_error = max(float(np.linalg.norm(o-origin)) for o in origins)
    if corner_error > 0.002:
        raise ValueError(f"Local footprint geometry mismatch: {corner_error} m")

    station_rows = read_csv(args.r54 / "data/stations.csv")
    bad_values = bad_cells = ambiguous = 0
    max_station_error = 0.0
    for r in station_rows:
        u,v = cell_index(r["cell"])
        raw = float(tile[y0+v,x0+u])
        patch = tile[y0+v-1:y0+v+2,x0+u-1:x0+u+2]
        diffs = [abs(raw-float(r["surface_EGM2008_m"])),
                 abs(float(patch.min())-float(r["local_min_m"])),
                 abs(float(patch.max())-float(r["local_max_m"]))]
        max_station_error = max(max_station_error,*diffs)
        bad_values += any(d > 0.000501 for d in diffs)
        east = float(r["east_local_m"])+origin[0]
        north = float(r["north_local_m"])+origin[1]
        lon,lat = trans.transform(east,north)
        col = inv[0]+inv[1]*lon+inv[2]*lat
        row = inv[3]+inv[4]*lon+inv[5]*lat
        if (math.floor(col),math.floor(row)) != (x0+u,y0+v):
            # Rounded local station coordinates can fall on an adjacent cell.
            # Bound this ambiguity by 2 mm around the pixel boundary.
            dx = max(x0+u-col,0,col-(x0+u+1))*30.0
            dy = max(y0+v-row,0,row-(y0+v+1))*31.0
            if math.hypot(dx,dy) <= 0.002:
                ambiguous += 1
            else:
                bad_cells += 1
    if bad_values or bad_cells:
        raise ValueError(f"Station mismatches: values={bad_values}, cells={bad_cells}")
    import importlib.util
    spec = importlib.util.spec_from_file_location("r54_resolution",args.r54/"resolution.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # resolution.py resolves DATA relative to its own file.
    actual = list(module.trials())
    published = read_csv(args.r54 / "data/registration_trials.csv")
    if len(actual) != len(published):
        raise ValueError("Registration trial count mismatch")
    for a,b in zip(actual,published):
        for key,val in a.items():
            if isinstance(val,(int,float)):
                if abs(val-float(b[key])) > 1e-7:
                    raise ValueError(f"Registration trial mismatch: {key}")
            elif str(val) != b[key]:
                raise ValueError(f"Registration trial mismatch: {key}")
    result = {
        "source_sha256": EXPECTED,
        "matching_raster_windows": len(candidates),
        "footprints_checked": len(mesh),
        "max_surface_rounding_difference_m": round(max(errors),7),
        "max_local_corner_difference_m": round(corner_error,7),
        "station_records_checked": len(station_rows),
        "max_station_value_rounding_difference_m": round(max_station_error,7),
        "station_cell_mismatches": bad_cells,
        "station_boundary_ambiguities_within_2mm": ambiguous,
        "registration_trials_reproduced": len(actual),
        "nominal_and_shift_trials": actual,
        "scope": "Raster consistency only; no independent survey control, bathymetry or hydraulic validation."
    }
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="nominal_and_shift_trials"},indent=2))


if __name__ == "__main__":
    main()
