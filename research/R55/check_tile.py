"""Optional source check. Requires private map and original tile as in R37.
Compares the published local lookups with GDAL sampling at the original scale.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
from osgeo import gdal
from pyproj import CRS
from pyproj.transformer import TransformerGroup
from compare import HERE, SRC, R54, read

gdal.UseExceptions()


def check(context,dem):
    meta = json.loads((R54/'method.json').read_text())
    for path,attr in [(context,'context_sha256'),(dem,'source_sha256')]:
        if hashlib.sha256(path.read_bytes()).hexdigest()!=meta[attr]:
            raise ValueError('Different source file')
    sheet=gdal.Open(str(context))
    raster=gdal.Open(str(dem))
    operation=TransformerGroup(CRS.from_epsg(2067),4326,always_xy=True,
                               allow_ballpark=False).transformers[0]
    if operation.description!=meta['transform']:
        raise ValueError('Check the coordinate operation')
    trace=json.loads((SRC/'R37/context_trace.json').read_text())
    origin=gdal.ApplyGeoTransform(sheet.GetGeoTransform(),*trace['bridge_symbol_anchor_px'])
    j=trace['points_px'].index(trace['bridge_symbol_anchor_px'])
    vertex=[x for x in read(R54/'local_axes.csv') if x['profile']=='road'][j]
    x0=origin[0]-float(vertex['east_local_m'])
    y0=origin[1]-float(vertex['north_local_m'])
    inv=gdal.InvGeoTransform(raster.GetGeoTransform())
    band=raster.GetRasterBand(1)
    count=0
    for case in ('R37_symbol','R54_crossing'):
        for r in read(HERE/(case+'.csv')):
            lon,lat=operation.transform(x0+float(r['x_local_m']),y0+float(r['y_local_m']))
            col,row=gdal.ApplyGeoTransform(inv,lon,lat)
            z=float(band.ReadAsArray(math.floor(col),math.floor(row),1,1)[0,0])
            if round(z,3)!=float(r['surface_EGM2008_m']):
                raise ValueError(f"Raster check failed for {case} label {r['label_id']}")
            count+=1
    if count!=42:
        raise ValueError('Incomplete label set')
    print(f'{count} direct raster samples agree at stored precision.')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--context',type=Path,required=True)
    cli.add_argument('--dem',type=Path,required=True)
    check(**vars(cli.parse_args()))
