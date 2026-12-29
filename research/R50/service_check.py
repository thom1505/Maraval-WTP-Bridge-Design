"""Trial cracked elastic stresses for the R49 transverse deck model."""
import csv
import importlib.util
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("r49", HERE.parent / "R49" / "deck_bending.py")
r49 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r49)

B, H, COVER, DIA = 1000., 200., 50., 16.
FC, FY, ES, EC = 35., 420., 200000., 30000.
SPACINGS = (100., 150., 200., 250., 300.)
Z_REFERENCE = 130 * 4448.2216152605 / 25.4  # N/mm, historical severe exposure example


def service_demand(section, width):
    if not math.isfinite(width) or width <= 0:
        raise ValueError("Positive finite trial strip width required")
    dead = (r49.SLAB + r49.SURFACING) * section["dead_integral"]
    factor = (1 + r49.IM) * r49.MP * r49.WHEEL / width
    return (dead + factor * min(0., section["live_low"][0]),
            dead + factor * max(0., section["live_high"][0]))


def cracked_stress(moment, spacing):
    """Singly reinforced cracked transformed section; moment is an absolute value."""
    if not all(math.isfinite(v) for v in (moment, spacing)) or moment < 0 or spacing <= 0:
        raise ValueError("Invalid moment or spacing")
    d = H - COVER - DIA / 2
    area = math.pi * DIA**2 / 4 * B / spacing
    n = ES / EC
    na = n * area
    c = 2 * na * d / (math.sqrt(na**2 + 2 * B * na * d) + na)
    inertia = B * c**3 / 3 + na * (d - c)**2
    fs = n * moment * 1e6 * (d - c) / inertia
    fc = moment * 1e6 * c / inertia
    dc = min(COVER, 50.8) + DIA / 2
    ac = 2 * dc * spacing
    reference = min(Z_REFERENCE / (dc * ac)**(1/3), .6 * FY)
    return dict(steel_mm2_per_m=area, neutral_axis_mm=c, inertia_mm4=inertia,
                steel_MPa=fs, concrete_MPa=fc, historical_reference_MPa=reference,
                elastic_yield_exceeded=fs > FY, reference_exceeded=fs > reference)


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def calculate():
    sections = [r49.section(round(-r49.HALF + 2*r49.HALF*i/330, 10)) for i in range(331)]
    summary, sensitivity = [], []
    for width in r49.STRIP_WIDTHS:
        values = [(s["t"], service_demand(s, width)) for s in sections]
        tn, (negative, _) = min(values, key=lambda v: v[1][0])
        tp, (_, positive) = max(values, key=lambda v: v[1][1])
        summary.append(dict(strip_width_m=width, positive_kNm_per_m=positive,
                            positive_station_m=tp, negative_kNm_per_m=negative,
                            negative_station_m=tn))
        for face, moment in (("bottom", max(0., positive)), ("top", max(0., -negative))):
            for spacing in SPACINGS:
                sensitivity.append(dict(strip_width_m=width, tension_face=face,
                    service_moment_kNm_per_m=moment, spacing_mm=spacing,
                    **cracked_stress(moment, spacing)))
    return summary, sensitivity


def main():
    summary, sensitivity = calculate()
    write_csv(HERE / "service_summary.csv", summary)
    write_csv(HERE / "crack_sensitivity.csv", sensitivity)
    for row in summary:
        print(row)


if __name__ == "__main__":
    main()
