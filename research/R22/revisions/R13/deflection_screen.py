"""R13 immediate elastic midspan displacement screening. Downward is positive."""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "R09"))
sys.path.insert(0, str(ROOT.parent / "R10"))
from hl93_screen import vehicles, LANE, IM, SPANS
from girder_screen import sections


def uniform_delta(w, span, ei):
    if span <= 0 or ei <= 0:
        raise ValueError("Positive span and EI required")
    return 5 * w * span**4 / (384 * ei)


def point_midspan(span, position):
    """Unit-load midspan deflection times EI, in m^3."""
    if span <= 0:
        raise ValueError("Positive span required")
    if position < 0 or position > span:
        return 0.0
    b = min(position, span - position)
    return b * (3 * span**2 - 4 * b**2) / 48


def roots(a, b, c):
    if abs(a) < 1e-12:
        return [] if abs(b) < 1e-12 else [-c / b]
    disc = b*b - 4*a*c
    if disc < 0:
        return []
    return [(-b - math.sqrt(disc)) / (2*a), (-b + math.sqrt(disc)) / (2*a)]


def truck_peak(span):
    """Max static truck midspan displacement times EI, across R09 spacings.

    Between axle crossings of supports and midspan the influence function is
    cubic. Evaluate interval ends and roots of its quadratic derivative.
    """
    if span <= 0:
        raise ValueError("Positive span required")
    best = (-1.0, "", 0.0)
    for name, axles in vehicles():
        if not name.startswith("truck_"):
            continue
        events = sorted({target - d for target in (0, span/2, span)
                         for d, _ in axles})
        candidates = list(events)
        for lo, hi in zip(events, events[1:]):
            mid = (lo + hi) / 2
            a = b = c = 0.0
            for offset, load in axles:
                pos = mid + offset
                if not 0 < pos < span:
                    continue
                if pos < span / 2:
                    aa, bb, cc = -12, -24*pos, 3*span**2 - 12*pos**2
                else:
                    rem = span - pos
                    aa, bb, cc = 12, -24*rem, 12*rem**2 - 3*span**2
                a += load * aa
                b += load * bb
                c += load * cc
            for u in roots(a, b, c):
                t = mid + u
                if lo < t < hi:
                    candidates.append(t)
        for start in candidates:
            val = sum(p * point_midspan(span, start+d) for d, p in axles)
            if val > best[0]:
                best = (val, name, start)
    return best


def screen(span, service_E_GPa, lanes, c, opts, truck=None):
    if span <= 0 or service_E_GPa <= 0 or lanes <= 0:
        raise ValueError("Positive span, modulus and lane count required")
    e_tr = opts["transfer_E_GPa"] * 1e6
    e_serv = service_E_GPa * 1e6
    if e_tr <= 0 or opts["girder_count"] <= 0:
        raise ValueError("Positive transfer modulus and girder count required")
    bare, comp = sections(c)
    ib, ic = bare[2], comp[2]
    strand = c["strand_centroid_from_girder_top_m"]
    eb, ec = strand - bare[1], strand - comp[1]
    pt, pe = c["trial_transfer_prestress_kN"], c["trial_effective_prestress_kN"]
    wg, ws = c["girder_self_weight_kN_per_m"], c["wet_slab_kN_per_m"]
    post = c["barriers_kN_per_m"] + c["surfacing_kN_per_m"]
    ei_tr, ei_comp = e_tr * ib, e_serv * ic
    # Prestress is a constant eccentric force on a straight tendon.
    camber = -pt * eb * span**2 / (8 * ei_tr)
    self_weight = uniform_delta(wg, span, ei_tr)
    wet = uniform_delta(ws, span, ei_tr)
    # Trial loss is applied after composite action develops.
    loss = (pt - pe) * ec * span**2 / (8 * ei_comp)
    superdead = uniform_delta(post, span, ei_comp)
    static = truck_peak(span)[0] if truck is None else truck
    share = lanes / opts["girder_count"]
    truck_delta = share * (1 + IM) * static / ei_comp
    lane_delta = share * uniform_delta(LANE, span, ei_comp)
    live = max(truck_delta, 0.25 * truck_delta + lane_delta)
    limit = span / opts["trial_L_over_delta"]
    return {
        "span_m": span, "service_E_GPa": service_E_GPa, "trial_lanes": lanes,
        "bare_I_m4": ib, "composite_I_m4": ic,
        "bare_e_m": eb, "composite_e_m": ec,
        "transfer_prestress_mm": camber * 1000,
        "self_weight_mm": self_weight * 1000,
        "transfer_net_mm": (camber + self_weight) * 1000,
        "wet_deck_increment_mm": wet * 1000,
        "wet_deck_net_mm": (camber + self_weight + wet) * 1000,
        "post_composite_loss_increment_mm": loss * 1000,
        "superimposed_dead_increment_mm": superdead * 1000,
        "service_permanent_net_mm": (camber + self_weight + wet + loss + superdead) * 1000,
        "truck_IM_midspan_mm": truck_delta * 1000,
        "lane_midspan_mm": lane_delta * 1000,
        "truck_quarter_plus_lane_mm": (0.25 * truck_delta + lane_delta) * 1000,
        "live_midspan_proxy_mm": live * 1000,
        "live_governing_case": "truck" if truck_delta >= 0.25*truck_delta + lane_delta else "quarter_truck_plus_lane",
        "illustrative_L_over_800_mm": limit * 1000,
        "live_proxy_over_L800": live / limit,
    }


def main():
    c = json.loads((ROOT.parent / "R10" / "trial_inputs.json").read_text())
    opts = json.loads((ROOT / "trial_inputs.json").read_text())
    rows = []
    for span in SPANS:
        truck = truck_peak(span)[0]
        for modulus in opts["service_E_GPa"]:
            for lanes in opts["trial_lanes"]:
                rows.append(screen(span, modulus, lanes, c, opts, truck))
    with (ROOT / "deflection_screen_results.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} immediate elastic screening cases.")


if __name__ == "__main__":
    main()

