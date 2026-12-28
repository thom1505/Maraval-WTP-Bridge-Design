"""R09: idealized global, single-lane HL-93 effects for simple spans."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KIP_KN = 4.4482216152605
FT_M = 0.3048
SPANS = (15.0, 20.0, 25.0, 30.0)
LANE = 0.64 * KIP_KN / FT_M
IM = 0.33
MP = 1.2
DEAD = 116.6875  # R08 assumed whole-deck permanent load, kN/m


def vehicles():
    """Axle forces in kN and offsets in m; rear spacing sampled every 1 ft."""
    for rear in range(14, 31):
        offsets = (0.0, 14 * FT_M, (14 + rear) * FT_M)
        loads = tuple(k * KIP_KN for k in (8, 32, 32))
        for direction in ("forward", "reverse"):
            d = offsets if direction == "forward" else tuple(offsets[-1] - x for x in offsets)
            yield f"truck_{rear}ft_{direction}", tuple(zip(d, loads))
    yield "tandem", ((0.0, 25 * KIP_KN), (4 * FT_M, 25 * KIP_KN))


def influence(span, section, position, kind):
    if span <= 0 or not 0 <= section <= span:
        raise ValueError("Invalid span or section")
    if position < 0 or position > span:
        return 0.0
    if kind == "moment":
        return min(position, section) * (span - max(position, section)) / span
    if kind == "left_reaction":
        return (span - position) / span
    if kind == "right_reaction":
        return position / span
    raise ValueError("Unknown effect")


def vehicle_effect(span, section, axles, start, kind):
    return sum(load * influence(span, section, start + offset, kind)
               for offset, load in axles)


def envelope_at(span, section, kind):
    """Max axle effect over translations at fixed section.

    Piecewise linear influence functions attain their extrema when an axle
    meets a support or the section. Include partial entry and exit.
    """
    best = None
    for name, axles in vehicles():
        starts = {target - offset for target in (0.0, section, span)
                  for offset, _ in axles}
        for start in sorted(starts):
            value = vehicle_effect(span, section, axles, start, kind)
            if best is None or value > best[0]:
                best = (value, name, start)
    if kind == "moment":
        lane = LANE * section * (span - section) / 2
    elif kind in ("left_reaction", "right_reaction"):
        lane = LANE * span / 2
    else:
        raise ValueError("Unknown effect")
    axle, name, start = best
    live = (1 + IM) * axle + lane
    return {"axle_static": axle, "lane": lane, "live_with_IM": live,
            "live_with_IM_and_MP": MP * live, "vehicle": name, "start_m": start}


def span_results(span):
    # Section grid includes midspan. Moment maximum is sampled, not continuous.
    moments = [(span * i / 200, envelope_at(span, span * i / 200, "moment"))
               for i in range(201)]
    x, moment = max(moments, key=lambda item: item[1]["live_with_IM"])
    mid = moments[100][1]
    left = envelope_at(span, 0, "left_reaction")
    right = envelope_at(span, span, "right_reaction")
    return {
        "span_m": span, "dead_midspan_kNm": DEAD * span**2 / 8,
        "dead_reaction_each_kN": DEAD * span / 2,
        "live_midspan_kNm_IM": mid["live_with_IM"],
        "live_peak_kNm_IM": moment["live_with_IM"],
        "live_peak_section_m": x,
        "live_peak_kNm_IM_MP": moment["live_with_IM_and_MP"],
        "peak_moment_vehicle": moment["vehicle"],
        "peak_moment_vehicle_start_m": moment["start_m"],
        "left_live_kN_IM": left["live_with_IM"],
        "right_live_kN_IM": right["live_with_IM"],
        "left_live_kN_IM_MP": left["live_with_IM_and_MP"],
        "right_live_kN_IM_MP": right["live_with_IM_and_MP"],
        "left_reaction_vehicle": left["vehicle"],
        "right_reaction_vehicle": right["vehicle"],
    }


def main():
    rows = [span_results(span) for span in SPANS]
    with (ROOT / "hl93_global_effects.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    for row in rows:
        print(f'{row["span_m"]:g} m: live moment with IM '
              f'{row["live_peak_kNm_IM"]:.1f} kN m, '
              f'left reaction {row["left_live_kN_IM"]:.1f} kN')


if __name__ == "__main__":
    main()

