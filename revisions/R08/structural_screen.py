"""R08 global simply-supported beam load effects, not a capacity design."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPANS = (15.0, 20.0, 25.0, 30.0)
# R04 assumed global longitudinal line loads, kN/m, across the entire deck.
DEAD = {"deck": 37.5, "girders": 56.25, "surfacing": 12.9375, "barriers": 10.0}


def uniform_effects(span, load):
    if span <= 0 or load < 0:
        raise ValueError("Positive span and nonnegative load required")
    return {
        "reaction_each_kN": load * span / 2,
        "midspan_moment_kNm": load * span**2 / 8,
        "EI_times_midspan_deflection_kNm3": 5 * load * span**4 / 384,
    }


def point_influence(span, position):
    """Reactions and midspan moment for a unit 1 kN vertical point load."""
    if span <= 0 or not 0 <= position <= span:
        raise ValueError("Point must lie on a positive span")
    left = (span - position) / span
    right = position / span
    moment = min(position, span - position) / 2
    return left, right, moment


def write_csv(name, rows):
    with (ROOT / name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    dead_load = sum(DEAD.values())
    effects = []
    influence = []
    for span in SPANS:
        permanent = uniform_effects(span, dead_load)
        unit_udl = uniform_effects(span, 1.0)
        effects.append({
            "assumed_support_span_m": span,
            "global_dead_load_kN_per_m": dead_load,
            "dead_reaction_each_kN": permanent["reaction_each_kN"],
            "dead_midspan_moment_kNm": permanent["midspan_moment_kNm"],
            "dead_EI_times_deflection_kNm3": permanent["EI_times_midspan_deflection_kNm3"],
            "unit_UDL_reaction_each_kN": unit_udl["reaction_each_kN"],
            "unit_UDL_midspan_moment_kNm": unit_udl["midspan_moment_kNm"],
            "unit_point_max_midspan_moment_kNm": span / 4,
        })
        for step in range(101):
            x = span * step / 100
            left, right, moment = point_influence(span, x)
            influence.append({
                "assumed_support_span_m": span,
                "unit_load_position_m": x,
                "left_reaction_kN": left,
                "right_reaction_kN": right,
                "midspan_moment_kNm": moment,
            })
    write_csv("global_load_effects.csv", effects)
    write_csv("unit_load_influence.csv", influence)
    print(f"Calculated {len(effects)} assumed spans and {len(influence)} unit-load positions")


if __name__ == "__main__":
    main()
