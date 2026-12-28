"""Plot drawing label proxies and an unregistered regional DEM sample."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
NAVY, TEAL, GOLD = "#193549", "#087e83", "#b87928"
ATTR = ("produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and Airbus Defence and Space GmbH 2014-2018\n"
        "provided under COPERNICUS by the European Union and ESA; all rights reserved. "
        "River geometry © OpenStreetMap contributors, ODbL.")


def read(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    plt.rcParams.update({"font.size": 10, "text.color": NAVY, "axes.spines.top": False,
                         "axes.spines.right": False, "svg.fonttype": "none"})
    fig, axes = plt.subplots(3, 1, figsize=(10, 10.5))
    fig.subplots_adjust(left=.12, right=.96, top=.91, bottom=.15, hspace=.67)
    fig.suptitle("Maraval profiles · separate evidence layers", fontsize=17, fontweight="bold")
    for ax, name, color in zip(axes[:2], ["road", "river"], [TEAL, GOLD]):
        rows = read(HERE.parent / "R30" / f"{name}_label_profile.csv")
        ax.scatter([float(r["station_m"]) for r in rows], [float(r["printed_level_m"]) for r in rows],
                   s=30, color=color)
        ax.set_title(f"{name.title()} drawing labels · approximate projected positions", loc="left", fontweight="bold")
        ax.set_xlabel("Drawing-axis distance (m)")
        ax.set_ylabel("Printed level (m)")
        ax.grid(alpha=.22)
    rows = read(HERE / "regional_dem_samples.csv")
    ax = axes[2]
    ax.scatter([float(r["regional_station_m"]) for r in rows],
               [float(r["copernicus_surface_m_egm2008"]) for r in rows], color=TEAL, s=30)
    ax.set_title("Regional Copernicus GLO-30 sample · not the bridge alignment", loc="left", fontweight="bold")
    ax.set_xlabel("Distance along separate mapped river reach (m)")
    ax.set_ylabel("DSM height (m EGM2008)")
    ax.grid(alpha=.22)
    fig.text(.12, .085, "Different axes and vertical references. No surveyed registration or datum conversion.", fontsize=10)
    fig.text(.12, .025, ATTR, fontsize=7)
    fig.savefig(HERE / "profile_evidence.svg", bbox_inches="tight")
    fig.savefig(HERE / "Maraval_R36_Profile_Evidence.pdf", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
