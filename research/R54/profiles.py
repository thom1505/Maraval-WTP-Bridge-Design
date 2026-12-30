"""Copernicus GLO-30 surface profiles in a local frame at the mapped crossing.
Only derived relative offsets and elevations are written. See README.md.
"""
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np
from osgeo import gdal
from pyproj.transformer import TransformerGroup
from pyproj import CRS
gdal.UseExceptions()
HERE=Path(__file__).resolve().parent
DEM='d3767db031118a6eeb62e3af5592a657f852f6ec52e4590a4ddbf6c6a7073820'
MAP='31a5c00d77185c761ea3c46743c369702ae2626602de7c797f667cb9318132be'
def dist(a):return np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
def at(xy,ss,s):
    if np.min(s)<ss[0]-1e-8 or np.max(s)>ss[-1]+1e-8:raise ValueError('Station outside trace')
    return np.stack([np.interp(s,ss,x) for x in xy.T],axis=-1)
def intersection(a,b):
    sa,sb=dist(a),dist(b);ans=[]
    for i,(p,u) in enumerate(zip(a,np.diff(a,axis=0))):
        for j,(q,v) in enumerate(zip(b,np.diff(b,axis=0))):
            mat=np.column_stack([u,-v])
            if abs(np.linalg.det(mat))<1e-10:continue
            t,r=np.linalg.solve(mat,q-p)
            if 0<=t<=1 and 0<=r<=1:
                ans.append((p+t*u,sa[i]+t*np.linalg.norm(u),sb[j]+r*np.linalg.norm(v)))
    if len(ans)!=1:raise ValueError('Expected one map intersection')
    return ans[0]
def write(path,data):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        w.writeheader();w.writerows(data)
def run(context,dem,lines,out):
    for path,sha in [(context,MAP),(dem,DEM)]:
        if hashlib.sha256(path.read_bytes()).hexdigest()!=sha:raise ValueError('Unexpected input '+path.name)
    trace=json.loads((HERE.parent/'R37/context_trace.json').read_text())
    m=gdal.Open(str(context));r=gdal.Open(str(dem))
    c=CRS.from_wkt(m.GetProjection())
    if c.is_compound:c=c.sub_crs_list[0]
    assert c.to_epsg()==2067 and CRS.from_wkt(r.GetProjection()).to_epsg()==4326
    assert [m.RasterXSize,m.RasterYSize]==trace['render_size_px']==[2100,1275]
    trans=TransformerGroup(c,4326,always_xy=True,allow_ballpark=False).transformers[0]
    if 'Naparima 1955 to WGS 84 (2)' not in trans.description:raise ValueError('Check transformation against R37')
    gt=m.GetGeoTransform()
    def xy(arr):
        return np.asarray(arr)@np.array([[gt[1],gt[4]],[gt[2],gt[5]]])+[gt[0],gt[3]]
    top,bot=[xy(np.array(a)*2100/1008) for a in json.loads(lines.read_text())]
    # Omit off-sheet strokes. The extracted lines run toward the bridge from each side.
    road=xy(trace['points_px'])
    river=np.vstack([top,bot[::-1]])
    orig,s0,t0=intersection(river,road)
    river-=orig;road-=orig
    S=dist(river)-s0;T=dist(road)-t0
    gap=[float(S[len(top)-1]),float(S[len(top)])]
    assert S.min()<-300 and S.max()>300 and 0<gap[0]<gap[1]
    rgt=r.GetGeoTransform();inv=gdal.InvGeoTransform(rgt); band=r.GetRasterBand(1)
    def cells(a):
        lon,lat=trans.transform(*(a+orig).T)
        return np.floor(np.column_stack((inv[0]+lon*inv[1]+lat*inv[2],
                                         inv[3]+lon*inv[4]+lat*inv[5]))).astype(int)
    center=cells(np.zeros((2,2)))[0]
    first=center-17; i,j=first
    block=band.ReadAsArray(int(i),int(j),35,35)
    assert block.shape==(35,35) and np.isfinite(block).all() and not np.any(block==band.GetNoDataValue())
    def corner(cc,rr):
        return np.array(trans.transform(rgt[0]+rgt[1]*cc+rgt[2]*rr,rgt[3]+rgt[4]*cc+rgt[5]*rr,direction='INVERSE'))-orig
    # Relabel the raster locally. The absolute tile indices and control points stay private.
    samples=[];summary=[];axes=[];panels=[];mesh=[]
    for row in range(1,34):
        for col in range(1,34):
            a=corner(i+col,j+row);b=corner(i+col+1,j+row);d=corner(i+col,j+row+1);e=corner(i+col+1,j+row+1)
            item={'cell':f'{col:02d}-{row:02d}','surface_m':round(float(block[row,col]),3)}
            for k,v in enumerate([a,b,e,d]):
                item['x'+str(k)],item['y'+str(k)]=np.round(v,3)
            mesh.append(item)
    def profile(name,a,s,l,h):
        # Offset stations in metres, including both trace endpoints and the zero station.
        st=np.unique(np.r_[l,np.arange(math.ceil(l),math.floor(h)+1),h,0.])
        pts=at(a,s,st); rc=cells(pts)-first
        rows=[]
        for u,(x,y),(col,row) in zip(st,pts,rc):
            if min(col,row)<1 or max(col,row)>33:raise ValueError('Enlarge window')
            patch=block[row-1:row+2,col-1:col+2]
            rec=dict(profile=name,station_m=round(float(u),3),east_local_m=round(float(x),3),north_local_m=round(float(y),3),
                     cell=f'{col:02d}-{row:02d}',surface_EGM2008_m=round(float(block[row,col]),3),
                     local_min_m=round(float(patch.min()),3),local_max_m=round(float(patch.max()),3),
                     on_join=int(name=='river' and gap[0]<u<gap[1]))
            rows.append(rec)
        samples.extend(rows)
        bounds=np.r_[st[0],(st[1:]+st[:-1])/2,st[-1]]
        idx=np.r_[0,1+np.where(np.any(np.diff(rc,axis=0)!=0,axis=1))[0],len(rows)]
        for aa,bb in zip(idx,idx[1:]):
            f=rows[aa]
            panels.append(dict(profile=name,from_m=round(float(bounds[aa]),3),to_m=round(float(bounds[bb]),3),
                cell=f['cell'],surface_EGM2008_m=f['surface_EGM2008_m'],local_min_m=f['local_min_m'],local_max_m=f['local_max_m']))
        z=np.array([v['surface_EGM2008_m'] for v in rows])
        summary.append(dict(profile=name,from_m=round(float(l),3),to_m=round(float(h),3),length_m=round(float(h-l),3),
             distinct_cells=len(set(v['cell'] for v in rows)),sample_min_m=z.min(),sample_max_m=z.max(),
             at_zero_m=z[st==0][0],surface_range_m=round(float(np.ptp(z)),3)))
        for u in np.unique(np.r_[l,s[(s>l)&(s<h)],h,0.]):
            x,y=at(a,s,u)
            axes.append(dict(profile=name,station_m=round(float(u),3),east_local_m=round(float(x),3),north_local_m=round(float(y),3)))
    profile('river',river,S,-300,300)
    profile('road',road,T,T[0],T[-1])
    for station in [-180,-90,0,90,180]:
        p=at(river,S,station)
        tangent=at(river,S,station+30)-at(river,S,station-30)
        normal=np.array([tangent[1],-tangent[0]])/np.linalg.norm(tangent)
        profile('XS%+04d'%station,np.array([p-120*normal,p+120*normal]),np.array([-120.,120.]),-120,120)
    assert len({v['cell'] for v in samples if v['station_m']==0 and v['profile'] in ['river','road','XS+000']})==1
    info=dict(source_sha256=DEM,context_sha256=MAP,transform=trans.description,grid='relative to mapped axis intersection, metres',height='Copernicus GLO-30 EGM2008 surface in metres',
        gap_stations_m=np.round(gap,3).tolist(),gap_length_m=round(gap[1]-gap[0],3),
        difference_from_R37_anchor_m=round(float(np.linalg.norm(xy(trace['bridge_symbol_anchor_px'])-orig)),3),
        crossing=next(a for a in samples if a['profile']=='river' and a['station_m']==0))
    out.mkdir(parents=True,exist_ok=True)
    for k,data in [('summary',summary),('stations',samples),('cell_runs',panels),('local_axes',axes),('cell_footprints',mesh)]:
        write(out/(k+'.csv'),data)
    (out/'method.json').write_text(json.dumps(info,indent=2)+'\n')
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    for a in ['context','dem','lines']:cli.add_argument('--'+a,type=Path,required=True)
    cli.add_argument('--out',type=Path,default=HERE/'data')
    run(**vars(cli.parse_args()))
