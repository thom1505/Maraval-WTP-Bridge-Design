"""R32 research screen. Trial geometry and loads are unverified; not for construction."""
import csv
import importlib.util
import json
from pathlib import Path
from section_model import flexural_compatibility

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / 'R22' / 'revisions'

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def trial_inputs():
    c = json.loads((ARCHIVE / 'R10' / 'trial_inputs.json').read_text())
    # Three trial girder axes at 1.2 m centres. Interior strip only.
    c['slab_trial_effective_width_m'] = 1.2
    c['wet_slab_kN_per_m'] = 1.2 * c['slab_thickness_m'] * 24.
    c['surfacing_kN_per_m'] = 2.5875 * 1.2 / 1.5
    # Barrier line load remains an independent placeholder per girder.
    return c

def calculate():
    r09 = load('r09', ARCHIVE / 'R09' / 'hl93_screen.py')
    r10 = load('r10', ARCHIVE / 'R10' / 'girder_screen.py')
    c = trial_inputs()
    area = c['trial_strand_area_mm2']
    d = 1000 * (c['slab_thickness_m'] + c['strand_centroid_from_girder_top_m'])
    fpe = 1000 * c['trial_effective_prestress_kN'] / area
    flex = flexural_compatibility(area, d, 1200., 200., c['slab_concrete_strength_MPa'],
                                 fpe, 1860., eps_dec=.0002, phi=.9)
    rows = []
    for span in (15., 20., 25.):
        loads = r09.span_results(span)
        for share in (.35, .45, .55):
            s = r10.screen(c, loads, share)
            rows.append(dict(span_m=span, assumed_live_share=share,
                trial_midspan_Mu_kNm=s['illustrative_strength_I_midspan_Mu_kNm'],
                trial_support_Vu_kN=s['illustrative_strength_I_support_Vu_kN'],
                transfer_top_MPa=s['transfer_top_MPa'],
                transfer_bottom_MPa=s['transfer_bottom_MPa'],
                service_top_MPa=s['service_with_live_top_MPa'],
                service_bottom_MPa=s['service_with_live_bottom_MPa'],
                flexure_status=flex['status'], flexure_mode=flex.get('failure_mode',''),
                model_phi_Mn_kNm=flex.get('phi_Mn_kNm',''),
                Mu_over_model_phi_Mn=(s['illustrative_strength_I_midspan_Mu_kNm']/flex['phi_Mn_kNm']
                    if flex.get('phi_Mn_kNm',0)>0 else ''),
                force_residual_N=flex.get('force_residual_N','')))
    return rows

def main():
    rows = calculate()
    with (HERE/'trial_screen.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        print(f"{r['span_m']:g} m / {r['assumed_live_share']:.0%}: "
              f"Mu={r['trial_midspan_Mu_kNm']:.1f} kNm, "
              f"Vu={r['trial_support_Vu_kN']:.1f} kN, {r['flexure_mode']}")

if __name__=='__main__':
    main()
