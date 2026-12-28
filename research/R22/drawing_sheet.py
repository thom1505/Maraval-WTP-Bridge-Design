"""Generate the R22 preliminary drawing-sheet HTML from documented trial geometry.
Run from any directory with Python 3. No third-party packages are required.
The drawing is a schematic for research communication, not construction.
"""
import html
def esc(s): return html.escape(str(s),quote=True)
def line(x,y,X,Y,c='#587781',w=1.3,d=''):
 return f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{c}" stroke-width="{w}" {d}/>'
def rect(x,y,w,h,fill,stroke='none',sw=1):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def text(x,y,s,size=14,anchor='start',color='#244453',weight=500,extra=''):
 return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{color}" font-weight="{weight}" {extra}>{esc(s)}</text>'
def svg(w,h,title,desc,body,cls=''):
 return f'<svg xmlns="http://www.w3.org/2000/svg" class="{cls}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><desc>{esc(desc)}</desc>{body}</svg>'
def dim(x,X,y,label,sz=14):
 mid=(x+X)/2
 return (line(x,y,X,y)+line(x,y-5,x,y+5)+line(X,y-5,X,y+5)
   +f'<rect x="{mid-len(label)*sz*.27-5}" y="{y-18}" width="{len(label)*sz*.54+10}" height="17" rx="3" fill="#fff"/>'
   +text(mid,y-5,label,sz,'middle',weight=700))
def deck(compact=False):
 if compact:
  W,H,x,scale,top,surf,slab,depth=400,193,20,48,62,4,10,77
  ys=(20,46); fs=15
 else:
  W,H,x,scale,top,surf,slab,depth=760,285,70,80,75,6,16,128
  ys=(28,57); fs=15
 end=x+7.5*scale; centers=[x+(0.75+1.5*i)*scale for i in range(5)]
 b=dim(x,end,ys[0],'7.50 m',fs)+dim(centers[1],centers[2],ys[1],'1.50 m',fs)
 b+=line(x,ys[0]+4,x,top-3)+line(end,ys[0]+4,end,top-3)
 for c in centers[1:3]: b+=line(c,ys[1]+4,c,top-3,'#829b9f',1,'stroke-dasharray="3 3"')
 b+=rect(x,top,end-x,surf,'#527585')+rect(x,top+surf,end-x,slab,'#c1d9cf','#527c70')
 start=top+surf+slab; fw=.75*scale; web=.15*scale; tf=.2*scale; bf=.25*scale
 for i,c in enumerate(centers):
  a=c-fw/2; r=c+fw/2; l=c-web/2; q=c+web/2; bottom=start+depth
  b+=f'<path d="M{a} {start} H{r} V{start+tf} H{q} V{bottom-bf} H{r} V{bottom} H{a} V{bottom-bf} H{l} V{start+tf} H{a}Z" fill="#87b4a2" stroke="#336d5d" stroke-width="1.3"/>'
  b+=text(c,bottom+19,'G'+str(i+1),13,'middle',weight=700)
 if not compact:
  b+=dim(x,centers[0],266,'0.75 m',13)+dim(centers[-1],end,266,'0.75 m',13)
 return svg(W,H,'Trial deck transverse section','Five girders at 1.50 m centres, 7.50 m deck width and 0.75 m overhangs. Surfacing 0.075 m and slab 0.20 m.',b,'deck-compact' if compact else 'deck-wide')
def girder():
 b=rect(58,34,150,20,'#c1d9cf','#527c70')
 b+=f'<path d="M95 54 H170 V74 H140 V189 H170 V214 H95 V189 H125 V74 H95Z" fill="#87b4a2" stroke="#336d5d" stroke-width="1.5"/>'
 b+=line(132.5,27,132.5,219,'#467e70',1,'stroke-dasharray="4 4"')
 b+=line(48,54,48,214)+line(42,54,55,54)+line(42,214,55,214)
 b+=text(35,134,'1.60 m',14,'middle',weight=700,extra='transform="rotate(-90 35 134)"')
 for x,y,label in [(208,44,'0.20 m slab'),(170,64,'0.20 m top'),(140,130,'0.15 m web'),(170,202,'0.25 m bottom')]:
  b+=line(x,y,229,y,'#587781',1.2)+text(235,y+5,label,14,weight=650)
 b+=dim(95,170,240,'0.75 m',13)+text(132.5,266,'Both flanges',13,'middle')
 return svg(370,275,'Trial girder section','1.60 m girder depth, 0.75 m flanges, 0.20 m top and 0.25 m bottom flange thickness, 0.15 m web. The slab is 0.20 m thick.',b)
def strands():
 b=rect(169.75,16,67.5,39,'#87b4a2','#336d5d')+rect(35,55,337.5,112.5,'#b9d5c8','#336d5d',1.4)
 b+=line(203.75,17,203.75,169,'#527c70',1,'stroke-dasharray="4 4"')
 cy=55+79.8222222222222*.45
 b+=line(35,cy,372.5,cy,'#805313',1.4,'stroke-dasharray="5 3"')
 for n,y,color in [(8,57.6,'#006e65'),(10,97.6,'#315c76')]:
  for j in range(n):
   x=203.75+(j-(n-1)/2)*40*.45; yy=55+y*.45
   b+=f'<circle cx="{x}" cy="{yy}" r="3.42" fill="{color}" stroke="#fff" stroke-width=".7"/>'
 b+=line(22,55,22,167.5)+line(16,55,30,55)+line(16,167.5,30,167.5)
 b+=text(12,111,'250 mm',13,'middle',weight=700,extra='transform="rotate(-90 12 111)"')
 b+=dim(35,372.5,192,'750 mm',14)
 b+=text(203.75,224,'Bottom flange · trial strand positions',14,'middle',weight=650)
 b+=text(203.75,245,'Dashed amber line · strand centroid',13,'middle',color='#805313')
 return svg(405,256,'R22 trial strand packing','Bottom flange 750 by 250 mm. Eight strands at 57.6 mm and ten at 97.6 mm below flange top. Centroid 79.82 mm below top.',b)
def elevation():
 b=dim(42,378,25,'25 m trial span',15)
 b+=line(42,29,42,64,'#829b9f',1,'stroke-dasharray="3 3"')+line(378,29,378,64,'#829b9f',1,'stroke-dasharray="3 3"')
 b+=rect(42,64,336,8,'#527585')+rect(42,72,336,17,'#87b4a2','#336d5d')
 for x in (42,378):
  b+=f'<path d="M{x} 89 l-11 18 h22Z" fill="#d4e4dd" stroke="#527c70" stroke-width="1.5"/>'
  b+=line(x-15,110,x+15,110)
 b+=text(210,132,'Idealised bearing lines',14,'middle')
 return svg(420,143,'Simply supported trial elevation','Schematic bearing-to-bearing span of 25 metres. Depth exaggerated for clarity. No support or foundation detail is specified.',b)
sheet=f'''<figure class="research-figure drawing-sheet" id="drawing-sheet">
<div class="sheet-heading"><div><span class="label">R22 · trial drawing sheet</span><h3>Bridge geometry and strand layout</h3></div><span class="sheet-status">Preliminary</span></div>
<p class="muted">Dimensioned schematics of the 25 m research trial. These views are not construction drawings.</p>
<div class="drawing-view"><div class="view-title"><span>A</span><h4>Transverse deck section</h4></div>
{deck()}{deck(True)}
<p>7.50 m deck · five girders at 1.50 m centres · 0.75 m edge overhangs. Surfacing 0.075 m and slab 0.20 m.</p></div>
<div class="drawing-grid"><div class="drawing-view"><div class="view-title"><span>B</span><h4>Trial girder section</h4></div>
{girder()}<p>Girder depth excludes the slab. The 1.50 m effective slab width per girder is a modelling assumption.</p></div>
<div class="drawing-view"><div class="view-title"><span>C</span><h4>Bottom flange strand detail</h4></div>
{strands()}<div class="strand-key"><span><i style="background:#006e65"></i>8 strands at 57.6 mm</span><span><i style="background:#315c76"></i>10 strands at 97.6 mm</span></div>
<p>Depths from bottom-flange top. Trial diameter 15.2 mm, pitch 40 mm, cover 50 mm. Centroid 79.82 mm below flange top.</p></div></div>
<div class="drawing-view elevation-view"><div class="view-title"><span>D</span><h4>Longitudinal span</h4></div>{elevation()}
<p>Simply supported trial, depth exaggerated. The 25 m structural span and 20 m reference hydraulic opening are separate assumptions. Bearings and foundations remain unverified.</p></div>
<figcaption>Geometry follows the R19 grillage and R22 trial layout. Actual detailing, transfer zones, cover and site levels require engineering verification.</figcaption>
<a class="source" href="https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/main/research/R22/revisions/R22/layout_18_coordinates.csv">Strand coordinates ↗</a>
<a class="source" href="https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/main/research/R22/revisions/R19/trial_properties.py">Section model ↗</a>
<a class="source" href="https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/main/research/R22/revisions/R22/compatibility.py">R22 model ↗</a>
<a class="source" href="https://github.com/thom1505/Maraval-WTP-Bridge-Design/blob/main/research/R22/drawing_sheet.py">Drawing source ↗</a></figure>'''

if __name__ == "__main__":
    print(sheet)
