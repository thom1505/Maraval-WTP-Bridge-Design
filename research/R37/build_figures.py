"""Plot separately referenced drawing labels and provisionally located DSM samples."""
import argparse
import csv
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
NAVY, TEAL, GOLD = "#193549", "#087e83", "#b87928"
ATTR = ("produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and Airbus Defence and Space GmbH 2014-2018\n"
        "provided under COPERNICUS by the European Union and ESA; all rights reserved.")


def read(p):
    with p.open(newline="") as f:
        return list(csv.DictReader(f))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--context-image", type=Path, help="GDAL-rendered context PDF at 2100 x 1275 pixels")
    args = p.parse_args()
    plt.rcParams.update({"font.size": 10, "text.color": NAVY, "axes.spines.top": False,
                         "axes.spines.right": False, "svg.fonttype": "none"})
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.5))
    fig.subplots_adjust(left=.09, right=.97, top=.82, bottom=.20, hspace=.55, wspace=.34)
    fig.suptitle("Layout2 and satellite terrain · provisional placement", fontsize=16, fontweight="bold")
    for i, name in enumerate(("road", "river")):
        labels = read(HERE.parent / "R30" / f"{name}_label_profile.csv")
        dem = [r for r in read(HERE / f"{name}_dem_profile.csv") if r["dem_surface_m_egm2008"]]
        a, b = axes[i]
        a.scatter([float(r["station_m"]) for r in labels], [float(r["printed_level_m"]) for r in labels], color=GOLD)
        b.scatter([float(r["drawing_axis_station_m"]) for r in dem],
                  [float(r["dem_surface_m_egm2008"]) for r in dem], color=TEAL)
        a.set_title(f"{name.title()} · printed labels")
        b.set_title(f"{name.title()} · sampled DSM")
        a.set_ylabel("Printed level (m)")
        b.set_ylabel("Height (m EGM2008)")
        for ax in (a,b):
            ax.set_xlabel("Drawing-axis distance (m)")
            ax.grid(alpha=.22)
    fig.text(.09, .105, "Single approximate map anchor and assumed north/scale. No vertical datum conversion.", fontsize=10)
    fig.text(.09, .035, ATTR, fontsize=7)
    fig.savefig(HERE / "provisional_profiles.svg", bbox_inches="tight")
    fig.savefig(HERE / "Maraval_R37_Georeferenced_Profile_Review.pdf", bbox_inches="tight")
    plt.close(fig)
    if args.context_image:
        im = plt.imread(args.context_image)
        if im.shape[:2] != (1275,2100):
            raise ValueError("Unexpected context raster size")
        trace = json.loads((HERE / "context_trace.json").read_text())
        fig, ax = plt.subplots(figsize=(10, 6.6))
        ax.imshow(im, extent=(-.5,2099.5,1274.5,-.5))
        points = trace["points_px"]
        ax.plot([p[0] for p in points], [p[1] for p in points], color=TEAL, lw=2, label="Approximate context road trace")
        x,y = trace["bridge_symbol_anchor_px"]
        ax.scatter([x],[y],s=75,facecolor=GOLD,edgecolor="white",zorder=5,label="Assumed map anchor")
        ax.set(xlim=(550,1280),ylim=(870,380),title="Context map · visual trace and assumed anchor")
        ax.axis("off")
        ax.legend(loc="lower right",fontsize=8)
        fig.savefig(HERE / "context_registration.png",bbox_inches="tight",dpi=130)
        plt.close(fig)


if __name__ == "__main__":
    main()
