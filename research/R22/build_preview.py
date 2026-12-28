import csv,json
from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):
    with (root/"revisions/R22"/name).open() as f: return list(csv.DictReader(f))
data={"flex":read("flexure_sensitivity.csv"),"shear":read("shear_sensitivity.csv"),
      "layout":read("layout_resistance.csv")}
html='''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Maraval WTP Bridge R22</title><style>
*{box-sizing:border-box}body{margin:0;background:#edf3f5;color:#18384b;font:16px/1.55 system-ui,sans-serif}
header{background:#123449;color:white;padding:3rem max(5vw,1rem)}header small{color:#b9dce2;letter-spacing:.12em}
h1{font-size:clamp(2rem,5vw,3.5rem);line-height:1.1;margin:.5rem 0}main{max-width:1080px;margin:auto;padding:1rem}
section{background:white;border:1px solid #d5e1e6;border-radius:12px;padding:1.4rem;margin:1rem 0}
h2{margin-top:0}.notice{border-left:4px solid #a96c17;padding-left:1rem}.controls,.cards{display:flex;gap:1rem;flex-wrap:wrap}
label{display:block;font-weight:600}select{font:inherit;padding:.4rem;border:1px solid #92aab5;border-radius:5px}
.card{flex:1;min-width:180px;padding:1rem;background:#eaf2f5;border-radius:8px}.card strong{display:block;font-size:1.5rem}
a{color:#075d83}table{border-collapse:collapse;width:100%}td,th{padding:.6rem;border-bottom:1px solid #d5e1e6;text-align:left}
</style></head><body><header><small>MARAVAL WATER TREATMENT PLANT · R22</small>
<h1>Access Bridge Research</h1><p>Strain compatibility and sectional shear</p></header><main>
<section><h2>Research limits</h2><p class="notice">These are conditional trials. Rupture-controlled results do not establish ductility or an approved resistance. The shear reinforcement branch and load distribution remain unverified.</p></section>
<section><h2>Flexural sensitivity</h2><div class="controls">
<div><label for="area">Area (mm²)</label><select id="area"><option selected>2400</option><option>2380</option><option>2520</option><option>2660</option></select></div>
<div><label for="fpu">Trial fpu (MPa)</label><select id="fpu"><option>1770</option><option selected>1860</option><option>1960</option></select></div>
<div><label for="loss">Loss fraction</label><select id="loss"><option>0.15</option><option selected>0.2</option><option>0.3</option></select></div>
<div><label for="dec">Decompression strain</label><select id="dec"><option>0</option><option selected>0.0002</option><option>0.0004</option></select></div>
</div><div class="cards" id="flex" aria-live="polite"></div></section>
<section><h2>Sectional shear</h2><div class="controls">
<div><label for="share">Trial share</label><select id="share"><option>0.35</option><option selected>0.45</option><option>0.55</option></select></div>
<div><label for="fpo">Trial fpo (MPa)</label><select id="fpo"><option>1000</option><option selected>1200</option><option>1400</option></select></div>
<div><label for="av">Av/s (mm²/mm)</label><select id="av"><option>0.4</option><option selected>0.7</option><option>1.0</option><option>1.4</option></select></div>
</div><div class="cards" id="shear" aria-live="polite"></div></section>
<section><h2>Methods and code</h2><ul>
<li><a href="revisions/R22/compatibility.py">Calculation code</a></li>
<li><a href="revisions/R22/flexure_sensitivity.csv">Flexure results</a></li>
<li><a href="revisions/R22/layout_18_coordinates.csv">18-strand trial coordinates</a></li>
<li><a href="revisions/R22/shear_sensitivity.csv">Shear results</a></li>
<li><a href="README.md">Assumptions and reproduction</a></li></ul></section>
</main><script>
const data=__DATA__, el=id=>document.getElementById(id);
const n=(r,k)=>Number(r[k]),fmt=(v,k=3)=>Number.isFinite(v)?v.toFixed(k):'Unresolved';
function cards(id,items){el(id).replaceChildren();for(const [label,value] of items){
const c=document.createElement('div');c.className='card';const a=document.createElement('span');a.textContent=label;
const b=document.createElement('strong');b.textContent=value;c.append(a,b);el(id).append(c);}}
function render(){
const v=id=>Number(el(id).value);
const f=data.flex.find(r=>n(r,'area_mm2')===v('area')&&n(r,'fpu_trial_MPa')===v('fpu')&&n(r,'loss_fraction')===v('loss')&&n(r,'decompression_strain_trial')===v('dec'));
cards('flex',[['Trial demand / resistance',f.DCR?fmt(n(f,'DCR')):'Unresolved'],['Limiting mode',f.failure_mode||f.status],['Strand stress (MPa)',f.fps_MPa?fmt(n(f,'fps_MPa'),0):'Unresolved']]);
const s=data.shear.find(r=>n(r,'share')===v('share')&&n(r,'fpo_trial_MPa')===v('fpo')&&n(r,'Av_per_s_mm2_mm')===v('av'));
cards('shear',[['Sampled demand / resistance',s.DCR?fmt(n(s,'DCR')):'Unresolved'],['Trial shear (kN)',s.Vu_kN?fmt(n(s,'Vu_kN'),0):'Unresolved'],['Beta / theta',s.beta?fmt(n(s,'beta'),2)+' / '+fmt(n(s,'theta_deg'),1)+'°':'Unresolved']]);}
for(const id of ['area','fpu','loss','dec','share','fpo','av'])el(id).addEventListener('change',render);render();
</script></body></html>'''
(root/"index.html").write_text(html.replace("__DATA__",json.dumps(data,separators=(",",":"))),encoding="utf-8")
