"""Prepare a coarse, illustrative terrain grid in context-map pixel space.
Requires GDAL, pyproj, numpy, scipy and Pillow. No hydraulic solver is used.
"""
import argparse
import hashlib
from pathlib import Path
import numpy as np
from osgeo import gdal
from pyproj import CRS
from pyproj.transformer import TransformerGroup
from scipy import ndimage as ndi
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

gdal.UseExceptions()
HERE = Path(__file__).resolve().parent
BOUNDS = (400, 180, 1550, 1000)  # displayed context pixels, top-left origin
# Context-map anchors only. Direction is assumed for display, not measured flow.
START = (1465, 180)
END = (400, 892)
HASHES = ("31a5c00d77185c761ea3c46743c369702ae2626602de7c797f667cb9318132be",
          "d3767db031118a6eeb62e3af5592a657f852f6ec52e4590a4ddbf6c6a7073820")


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def interpolate_path(points, step=3):
    d = np.r_[0., np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    s = np.linspace(0, d[-1], int(d[-1]/step)+1)
    return np.column_stack([np.interp(s, d, points[:, i]) for i in range(2)]), s


def trace_river(ctx):
    rgb = ctx.ReadAsArray()[:3].astype(np.int16)
    r,g,b = rgb
    mask = (b>210)&(r<175)&(g>110)&((b-r)>60)
    mask[:180]=False; mask[1000:]=False
    mask[:,:400]=False; mask[:,1550:]=False
    # Close small gaps where map annotations cross the river symbol.
    crop = ndi.binary_closing(mask[170:1010,390:1560], iterations=3)
    dist = ndi.distance_transform_edt(crop)
    yy,xx = np.nonzero(crop)
    ids = np.full(crop.shape,-1,dtype=np.int32)
    ids[yy,xx]=np.arange(len(xx))
    rows=[]; cols=[]; weights=[]
    for dy,dx in [(0,1),(1,0),(1,1),(1,-1)]:
        y2=yy+dy; x2=xx+dx
        valid=(y2>=0)&(y2<crop.shape[0])&(x2>=0)&(x2<crop.shape[1])
        a=np.flatnonzero(valid)
        b=ids[y2[a],x2[a]]
        good=b>=0; a=a[good]; b=b[good]
        cost=np.hypot(dx,dy)/(0.5+np.minimum(dist[yy[a],xx[a]],dist[yy[b],xx[b]]))**1.5
        rows.extend(a); cols.extend(b); weights.extend(cost)
    graph=coo_matrix((weights,(rows,cols)),shape=(len(xx),len(xx))).tocsr()
    def nearest(point):
        x,y=point
        return int(np.argmin((xx+390-x)**2+(yy+170-y)**2))
    source,target=nearest(START),nearest(END)
    _,pred=dijkstra(graph,directed=False,indices=source,return_predecessors=True)
    path=[target]
    while path[-1]!=source:
        prev=int(pred[path[-1]])
        if prev<0: raise ValueError("Mapped river trace is disconnected")
        path.append(prev)
    path=path[::-1]
    pts=np.column_stack((xx[path]+390,yy[path]+170)).astype(float)
    # Reduce pixel stair-stepping without changing the schematic nature of the trace.
    pts=ndi.gaussian_filter1d(pts, sigma=3, axis=0, mode="nearest")
    return pts


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--context", type=Path, required=True)
    p.add_argument("--dem", type=Path, required=True)
    p.add_argument("--out", type=Path, default=HERE / "terrain.npz")
    a = p.parse_args()
    if (digest(a.context), digest(a.dem)) != HASHES:
        p.error("Source hashes differ from the documented inputs")
    ctx, dem = gdal.Open(str(a.context)), gdal.Open(str(a.dem))
    if (ctx.RasterXSize, ctx.RasterYSize) != (2100,1275):
        p.error("Unexpected context raster size")
    c = CRS.from_wkt(ctx.GetProjection())
    h = c.sub_crs_list[0] if c.is_compound else c
    ops = TransformerGroup(h, CRS.from_wkt(dem.GetProjection()), always_xy=True, allow_ballpark=False)
    if not ops.transformers:
        p.error("No supported horizontal transformation")
    transform = ops.transformers[0]
    gt = ctx.GetGeoTransform()
    inv = gdal.InvGeoTransform(dem.GetGeoTransform())
    def sample(pixels):
        x = gt[0] + pixels[:,0]*gt[1] + pixels[:,1]*gt[2]
        y = gt[3] + pixels[:,0]*gt[4] + pixels[:,1]*gt[5]
        lon, lat = transform.transform(x,y)
        col = inv[0]+lon*inv[1]+lat*inv[2]-.5
        row = inv[3]+lon*inv[4]+lat*inv[5]-.5
        # Bilinear resampling of the coarse source, not new survey information.
        c0, r0 = np.floor(col).astype(int), np.floor(row).astype(int)
        if np.any(c0<0) or np.any(r0<0) or np.any(c0+1>=dem.RasterXSize) or np.any(r0+1>=dem.RasterYSize):
            raise ValueError("Sample outside DEM")
        x0,x1,y0,y1 = c0.min(),c0.max()+2,r0.min(),r0.max()+2
        data = dem.GetRasterBand(1).ReadAsArray(int(x0),int(y0),int(x1-x0),int(y1-y0))
        cc,rr = c0-x0,r0-y0
        dx,dy = col-c0,row-r0
        return ((1-dx)*(1-dy)*data[rr,cc]+dx*(1-dy)*data[rr,cc+1]
                +(1-dx)*dy*data[rr+1,cc]+dx*dy*data[rr+1,cc+1])
    x0,y0,x1,y1 = BOUNDS
    # 20 context pixels ~6 m. Interpolated cells remain limited by the source DEM.
    nx,ny = 58,41
    gx,gy = np.meshgrid(x0+(np.arange(nx)+.5)*(x1-x0)/nx,
                        y0+(np.arange(ny)+.5)*(y1-y0)/ny)
    pixels = np.column_stack((gx.ravel(),gy.ravel()))
    z = sample(pixels).reshape(ny,nx)
    river, s = interpolate_path(trace_river(ctx))
    rz = sample(river)
    # Smooth the DEM-derived reference along the schematic river for display.
    rz = gaussian_filter1d(rz, sigma=12)
    distance, nearest = cKDTree(river).query(pixels)
    # Restrict nearest-river assignment to the part inside the map viewport.
    reference = rz[nearest].reshape(ny,nx)
    distance = distance.reshape(ny,nx)
    np.savez_compressed(a.out, terrain=z, reference=reference, distance=distance,
                        river=river, path_station=s, bounds=BOUNDS)
    print("Prepared",z.shape,"terrain range",round(z.min(),2),round(z.max(),2),
          "river reference range",round(rz.min(),2),round(rz.max(),2))


if __name__ == "__main__":
    main()
