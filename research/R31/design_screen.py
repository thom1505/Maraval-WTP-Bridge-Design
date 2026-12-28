"""R31 span sensitivity. Reuses R22 archive's R09/R10 methods; no design approval."""
import csv
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parent / 'R22' / 'revisions'

def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def calculate():
    r09 = load('r09', ARCHIVE / 'R09' / 'hl93_screen.py')
    r10 = load('r10', ARCHIVE / 'R10' / 'girder_screen.py')
    config = json.loads((ARCHIVE / 'R10' / 'trial_inputs.json').read_text())
    results = []
    for span in (15., 20., 25.):
        # R09's midspan envelope includes impact and the single-lane presence factor.
        loads = r09.span_results(span)
        mid_with_mp = r09.envelope_at(span, span / 2, 'moment')['live_with_IM_and_MP']
        for share in config['assumed_global_live_shares']:
            s = r10.screen(config, loads, share)
            results.append({
                'trial_span_m': span, 'assumed_live_share': share,
                'global_live_midspan_with_IM_MP_kNm': mid_with_mp,
                'factored_trial_girder_moment_kNm': s['illustrative_strength_I_midspan_Mu_kNm'],
                'factored_trial_girder_support_shear_kN': s['illustrative_strength_I_support_Vu_kN'],
                'legacy_conditional_phi_Mn_kNm': s['conditional_phi_Mn_kNm'],
                'legacy_Mu_over_phi_Mn': s['conditional_Mu_over_phi_Mn'],
                'transfer_top_MPa_compression_positive': s['transfer_top_MPa'],
                'transfer_bottom_MPa_compression_positive': s['transfer_bottom_MPa'],
                'service_top_MPa_compression_positive': s['service_with_live_top_MPa'],
                'service_bottom_MPa_compression_positive': s['service_with_live_bottom_MPa'],
            })
    return results

def main():
    rows = calculate()
    with (HERE / 'span_sensitivity.csv').open('w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for r in rows:
        print(f"{r['trial_span_m']:g} m / {r['assumed_live_share']:.0%}: "
              f"Mu {r['factored_trial_girder_moment_kNm']:.1f} kNm, "
              f"Vu {r['factored_trial_girder_support_shear_kN']:.1f} kN")

if __name__ == '__main__':
    main()
