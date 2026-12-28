"""Sample a regional public river reach, independent of the bridge drawing.
Requires GDAL Python bindings, numpy and pyproj. No site registration is implied.
"""
import argparse
import csv
import math
import xml.etree.ElementTree as ET
from osgeo import gdal
from pyproj import Transformer

gdal.UseExceptions()


def sample(dem_path, osm_path, out_path):
    root = ET.parse(osm_path).getroot()
    nodes = {n.get("id"): (float(n.get("lon")), float(n.get("lat"))) for n in root.findall("node")}
    way = next(w for w in root.findall("way") if w.get("id") == "1339847612")
    pts = [nodes[n.get("ref")] for n in way.findall("nd")]
    to_utm = Transformer.from_crs(4326, 32620, always_xy=True)
    to_geo = Transformer.from_crs(32620, 4326, always_xy=True)
    xy = [to_utm.transform(*p) for p in pts]
    cumulative = [0.]
    for a, b in zip(xy, xy[1:]):
        cumulative.append(cumulative[-1] + math.dist(a, b))
    if cumulative[-1] < 240:
        raise ValueError("Source way is too short")
    ds = gdal.Open(dem_path)
    if not ds or not ds.GetProjection():
        raise ValueError("A georeferenced raster is required")
    from osgeo import osr
    sr = osr.SpatialReference(wkt=ds.GetProjection())
    if sr.GetAuthorityCode(None) != "4326":
        raise ValueError("Regional sample expects the source EPSG:4326 tile")
    inv = gdal.InvGeoTransform(ds.GetGeoTransform())
    band = ds.GetRasterBand(1)
    nodata = band.GetNoDataValue()
    rows = []
    for station in range(0, 241, 30):
        i = next(i for i in range(1, len(cumulative)) if cumulative[i] >= station)
        t = (station - cumulative[i-1]) / (cumulative[i] - cumulative[i-1])
        x = xy[i-1][0] + t * (xy[i][0] - xy[i-1][0])
        y = xy[i-1][1] + t * (xy[i][1] - xy[i-1][1])
        lon, lat = to_geo.transform(x, y)
        col, row = map(math.floor, gdal.ApplyGeoTransform(inv, lon, lat))
        if not (0 <= col < ds.RasterXSize and 0 <= row < ds.RasterYSize):
            raise ValueError("Sample outside raster")
        z = float(band.ReadAsArray(col, row, 1, 1)[0, 0])
        if not math.isfinite(z) or (nodata is not None and z == nodata):
            raise ValueError("No valid elevation at sample")
        rows.append((station, z, row, col))
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["regional_station_m", "copernicus_surface_m_egm2008", "raster_row", "raster_col"])
        w.writerows(rows)
    print(f"Sampled {len(rows)} points; OSM way version {way.get('version')}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--dem", required=True)
    p.add_argument("--osm", required=True)
    p.add_argument("--out", default="regional_dem_samples.csv")
    a = p.parse_args()
    sample(a.dem, a.osm, a.out)
