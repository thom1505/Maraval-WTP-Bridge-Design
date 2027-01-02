"""Plot R63 B02 local and cumulative residuals from results/edges.csv."""
import argparse
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main():
    root = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=root / "results/edges.csv")
    parser.add_argument("--output", type=Path, default=root / "figures")
    args = parser.parse_args()
    with args.input.open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["case_id"] == "B02"]
    if not rows:
        raise ValueError("No B02 edges found")
    styles = [
        ("arithmetic", "Arithmetic", "#a44729", "-"),
        ("geometric", "Geometric", "#3266a2", "--"),
        ("harmonic", "Harmonic", "#70569b", ":"),
        ("average_conveyance", "Average conveyance", "#08776b", "-."),
    ]
    with plt.rc_context({"font.family": "DejaVu Sans", "font.size": 8,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "svg.fonttype": "none", "pdf.fonttype": 42}):
        fig, axes = plt.subplots(2, 1, figsize=(3.5, 4.3), sharex=True)
        for method, label, color, style in styles:
            group = sorted((r for r in rows if r["method"] == method),
                           key=lambda r: -float(r["upstream_rs"]))
            if len(group) != 120:
                raise ValueError(f"Expected 120 B02 edges for {method}")
            x = [float(r["downstream_rs"]) for r in group]
            axes[0].plot(x, [1000*float(r["residual_m"]) for r in group],
                         color=color, ls=style, lw=1.2, label=label)
            axes[1].plot(x, [1000*float(r["cumulative_residual_m"]) for r in group],
                         color=color, ls=style, lw=1.2)
        for ax, label, tag in zip(axes, ("Local residual (mm)", "Cumulative residual (mm)"),
                                  ("a", "b")):
            ax.axvspan(290, 310, color="#b5c9c5", alpha=.35, zorder=0)
            ax.axhline(0, color="#555", lw=.6, zorder=0)
            ax.grid(axis="y", color="#ddd", lw=.5)
            ax.set_ylabel(label)
            ax.text(.02, .94, f"({tag})", transform=ax.transAxes, va="top",
                    bbox={"facecolor":"white", "edgecolor":"none", "alpha":.8})
        axes[1].set_xlim(600, 0)
        axes[1].set_xlabel("River station (m), downstream to right")
        handles, labels = axes[0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False,
                   bbox_to_anchor=(.5, .015), fontsize=7)
        fig.subplots_adjust(left=.21, right=.97, top=.97, bottom=.23, hspace=.24)
        args.output.mkdir(parents=True, exist_ok=True)
        for ext in ("svg", "pdf", "png"):
            fig.savefig(args.output / ("B02_residuals." + ext), dpi=400,
                        facecolor="white")
        plt.close(fig)


if __name__ == "__main__":
    main()
