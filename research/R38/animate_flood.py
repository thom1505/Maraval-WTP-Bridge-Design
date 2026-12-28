"""Render an illustrative stage-and-tracer animation, not a hydraulic simulation.
Requires numpy, scipy, Pillow and ffmpeg. See README for limitations.
"""
import argparse
import subprocess
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
BOUNDS = (400,180,1550,1000)
W,H = 1280,1056
MAP_W,MAP_H = 1150,820
MAP_X,MAP_Y = 65,105
BG, FG, MUTED = "#101f2c", "#eff8ff", "#b5c9d6"
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    try:
        return ImageFont.truetype(str(FONT_DIR/name),size)
    except OSError:
        return ImageFont.load_default(size=size)


def make_renderer(terrain_path, context_path):
    data=np.load(terrain_path)
    z, ref, distance, river, s = (data[k] for k in
                                ("terrain","reference","distance","river","path_station"))
    full=Image.open(context_path).convert("RGB")
    if full.size != (2100,1275):
        raise ValueError("Context image must be the GDAL 2100 x 1275 render")
    base=full.crop(BOUNDS).resize((MAP_W,MAP_H),Image.Resampling.LANCZOS)
    x0,y0,_,_=BOUNDS
    # The display is interpolated from a coarse grid; it is not surveyed flood depth.
    @lru_cache(maxsize=91)
    def water(level_index):
        offset=-3.+4.5*level_index/90
        depth=ref+offset-z
        wet=depth>0
        labels,_=ndi.label(wet)
        seed_ids=np.unique(labels[wet & (distance<18)])
        seed_ids=seed_ids[seed_ids!=0]
        connected=wet & np.isin(labels,seed_ids)
        d=np.where(connected,depth,0).astype(np.float32)
        # Interpolation is only for smoother display.
        d=np.asarray(Image.fromarray(d).resize((MAP_W,MAP_H),Image.Resampling.BILINEAR))
        t=np.clip(d/4,0,1)
        rgba=np.zeros((MAP_H,MAP_W,4),np.uint8)
        rgba[:,:,0]=(40-25*t).astype(np.uint8)
        rgba[:,:,1]=(192-95*t).astype(np.uint8)
        rgba[:,:,2]=(235-35*t).astype(np.uint8)
        rgba[:,:,3]=(190*(1-np.exp(-np.maximum(d,0)/1.1))).astype(np.uint8)
        return Image.fromarray(rgba)
    def path_at(dist):
        q=np.clip(dist,0,s[-1])
        return np.array([np.interp(q,s,river[:,i]) for i in range(2)])
    fonts=[font(29,True),font(17),font(16,True),font(14),font(21,True)]
    def frame(t,duration):
        phase=(1-np.cos(2*np.pi*t/duration))/2
        index=int(round(90*phase))
        canvas=Image.new("RGB",(W,H),BG)
        panel=Image.alpha_composite(base.convert("RGBA"),water(index))
        tracer=ImageDraw.Draw(panel,"RGBA")
        # Direction and speed are illustrative; they are not computed velocities.
        for j in range(34):
            head=(j/34*s[-1]+t/duration*s[-1])%s[-1]
            if head<18 or head>s[-1]-6: continue
            tail=max(0,head-16-(j%3)*3)
            ds=np.linspace(tail,head,6)
            pts=[]
            for a in ds:
                p=path_at(a)
                p2=path_at(min(s[-1],a+2))
                tangent=p2-p
                norm=np.linalg.norm(tangent)
                if norm: p=p+np.array([-tangent[1],tangent[0]])/norm*((j%5)-2)*1.3
                pts.append((p[0]-x0,p[1]-y0))
            tracer.line(pts,fill=(4,65,105,185),width=5,joint="curve")
            tracer.line(pts,fill=(218,253,255,245),width=2,joint="curve")
        canvas.paste(panel.convert("RGB"),(MAP_X,MAP_Y))
        d=ImageDraw.Draw(canvas)
        d.text((65,20),"MARAVAL  /  FLOOD CONCEPT",font=fonts[0],fill=FG)
        d.text((65,61),"Context map  •  Copernicus GLO-30  •  no HEC-RAS run",font=fonts[1],fill=MUTED)
        d.rounded_rectangle((835,25,1215,62),radius=8,fill="#6b3822")
        d.text((850,34),"ILLUSTRATION  •  NOT A FORECAST",font=fonts[2],fill="#fff0d6")
        offset=-3+4.5*phase
        trend="RISING" if t<duration/2 else "RECEDING"
        d.text((65,943),f"{trend}  |  scenario offset {offset:+.1f} m",font=fonts[4],fill=FG)
        d.text((65,975),"Blue: illustrative wet area  •  White streaks: assumed direction, no measured velocity",
               font=fonts[3],fill=MUTED)
        d.rounded_rectangle((850,951,1215,962),radius=5,fill="#294656")
        if phase>0:
            d.rounded_rectangle((850,951,850+365*phase,962),radius=5,fill="#46c6e8")
        d.text((850,974),"Stage relative to smoothed surface",font=fonts[3],fill=MUTED)
        d.line((65,1004,1215,1004),fill="#294656",width=1)
        d.text((65,1010),"produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and Airbus Defence and Space GmbH 2014-2018",
               font=font(11),fill=MUTED)
        d.text((65,1028),"provided under COPERNICUS by the European Union and ESA; all rights reserved. Context map: supplied project PDF.",
               font=font(11),fill=MUTED)
        return canvas
    return frame


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--terrain",type=Path,required=True)
    p.add_argument("--context-image",type=Path,required=True)
    p.add_argument("--out",type=Path,default=HERE/"Maraval_R38_Flood_Concept.mp4")
    p.add_argument("--poster",type=Path,default=HERE/"flood_poster.png")
    p.add_argument("--preview",action="store_true")
    a=p.parse_args()
    render=make_renderer(a.terrain,a.context_image)
    render(9,18).save(a.poster)
    if a.preview: return
    fps,duration=20,18
    cmd=["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s",f"{W}x{H}","-r",str(fps),"-i","-","-an","-c:v","libx264",
         "-preset","fast","-crf","26","-pix_fmt","yuv420p","-movflags","+faststart",str(a.out)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for n in range(fps*duration):
            proc.stdin.write(render(n/fps,duration).tobytes())
        proc.stdin.close()
        if proc.wait()!=0: raise RuntimeError("ffmpeg encoding failed")
    except BaseException:
        proc.kill()
        raise


if __name__=="__main__":
    main()
