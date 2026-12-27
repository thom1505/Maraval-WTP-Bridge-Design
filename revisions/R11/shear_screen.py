"""R11 signed shear demand screening for an ideal simply supported girder."""
import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "R09"))
from hl93_screen import vehicles, LANE, IM, MP

# Trial offsets from the left bearing centreline, not code critical sections.
OFFSETS_M = (0.5, 1.0, 1.5)


def point_shear(span, section, position, load, side):
    """Shear just right of section; side is translation limit (-1 or +1)."""
    if span <= 0 or not 0 < section < span or side not in (-1, 1):
        raise ValueError("Require interior section, positive span and side ±1")
    if math.isclose(position, section, abs_tol=1e-9, rel_tol=0):
        return load * ((span - section) / span - (1 if side < 0 else 0))
    if position < 0 or position > span:
        return 0.0
    return load * ((span - position) / span - (1 if position < section else 0))


def shear_envelope(span, section):
    if span <= 0 or not 0 < section < span:
        raise ValueError("Section must be inside the span")
    # Full-span lane load, consistent with R09. This is not a patterned lane envelope.
    lane = LANE * (span / 2 - section)
    candidates = [(MP * lane, "lane_only", 0.0, 1)]
    for name, axles in vehicles():
        starts = {target - offset for target in (0.0, section, span)
                  for offset, _ in axles}
        for start in sorted(starts):
            for side in (-1, 1):
                axle = sum(point_shear(span, section, start + offset, load, side)
                           for offset, load in axles)
                candidates.append((MP * ((1 + IM) * axle + lane), name, start, side))
    return min(candidates, key=lambda z: z[0]), max(candidates, key=lambda z: z[0])


def screen(inputs, span, section, share):
    if not 0 <= share <= 1:
        raise ValueError("Share must be between zero and one")
    low, high = shear_envelope(span, section)
    dc = sum(inputs[k] for k in ("girder_self_weight_kN_per_m",
                                "wet_slab_kN_per_m", "barriers_kN_per_m"))
    dw = inputs["surfacing_kN_per_m"]
    if min(dc, dw) < 0:
        raise ValueError("Permanent loads must be nonnegative")
    factors = inputs["strength_I_factors"]
    permanent = (factors["DC"] * dc + factors["DW"] * dw) * (span / 2 - section)
    vmin = permanent + factors["LL_IM"] * share * low[0]
    vmax = permanent + factors["LL_IM"] * share * high[0]
    return {
        "span_m": span, "section_from_left_m": section, "assumed_live_share": share,
        "live_min_kN_IM_MP": share * low[0], "live_max_kN_IM_MP": share * high[0],
        "factored_min_kN": vmin, "factored_max_kN": vmax,
        "factored_max_abs_kN": max(abs(vmin), abs(vmax)),
        "min_vehicle": low[1], "min_start_m": low[2], "min_translation_side": low[3],
        "max_vehicle": high[1], "max_start_m": high[2], "max_translation_side": high[3],
    }


def main():
    inputs = json.loads((ROOT.parent / "R10" / "trial_inputs.json").read_text(encoding="utf-8"))
    rows = [screen(inputs, span, offset, share)
            for span in (15.0, 20.0, 25.0, 30.0)
            for offset in OFFSETS_M for share in inputs["assumed_global_live_shares"]]
    with (ROOT / "shear_screen_results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} trial shear-demand cases. No resistance check performed.")


if __name__ == "__main__":
    main()
