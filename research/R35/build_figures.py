"""Build illustrative R35 plots and review PDF. Requires matplotlib."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from alignment_envelope import envelope

HERE = Path(__file__).resolve().parent
NAVY, TEAL, GOLD, RED = "#193549", "#087e83", "#b87928", "#a5483e"
plt.rcParams.update({"font.size": 11, "text.color": NAVY, "axes.labelcolor": NAVY,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "axes.facecolor": "#f7fafb", "svg.fonttype": "none"})


def intervals():
    fig, ax = plt.subplots(figsize=(9, 4.6), layout="constrained")
    ax.hlines(2, 17.532 - 1.6, 17.532 + 1.6, color=TEAL, linewidth=8, label="Left tie grade interval")
    ax.hlines(1, 17.663 - 1.6, 17.663 + 1.6, color=GOLD, linewidth=8, label="Right tie grade interval")
    ax.axvline(20.4, color=RED, linestyle="--", linewidth=2, label="Minimum top for trial clearance")
    ax.axvline(19.132, color=TEAL, linestyle=":", linewidth=1.5)
    ax.text(19.132, 2.25, "19.132 m upper bound", ha="right", fontsize=9)
    ax.set(yticks=[1, 2], yticklabels=["Right proxy", "Left proxy"], ylim=(.5, 2.6),
           xlim=(15.5, 21), xlabel="Structural top elevation (m, assumed common reference)",
           title="Trial intervals do not overlap the clearance requirement")
    ax.grid(axis="x", alpha=.22)
    ax.legend(loc="lower left", fontsize=8)
    fig.supxlabel("20 m runs · 8% trial grade · water 18 m · freeboard 1 m · depth 1.4 m", fontsize=9)
    return fig


def lengths():
    fig, ax = plt.subplots(figsize=(9, 4.6), layout="constrained")
    for grade, color in [(5, RED), (8, GOLD), (10, TEAL)]:
        ws = [16.5 + i * .05 for i in range(91)]
        runs = [max(envelope(w, 1, 1.4, 17.532, 17.663, 20, 20, grade)[k]
                    for k in ("left_run_at_clearance_top_m", "right_run_at_clearance_top_m")) for w in ws]
        ax.plot(ws, runs, color=color, linewidth=2, label=f"{grade}% trial grade")
    ax.set(title="Approach run needed at the clearance-controlled top",
           xlabel="Hypothetical water elevation (m)", ylabel="Larger of the two required runs (m)")
    ax.grid(alpha=.22)
    ax.legend()
    fig.supxlabel("Freeboard 1 m · depth 1.4 m · printed labels used as hypothetical ties", fontsize=9)
    return fig


def main():
    with PdfPages(HERE / "Maraval_R35_Alignment_Review.pdf") as pdf:
        for name, func in [("grade_intervals.svg", intervals), ("required_runs.svg", lengths)]:
            fig = func()
            fig.savefig(HERE / name, bbox_inches="tight")
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)


if __name__ == "__main__":
    main()
