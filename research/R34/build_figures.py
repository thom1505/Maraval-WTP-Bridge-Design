"""Build R34 illustrative figures and review PDF. Requires matplotlib."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from vertical_alignment import trial, read_proxies, WATER, FREEBOARD, DEPTH

HERE = Path(__file__).resolve().parent
NAVY, TEAL, GOLD, RED = "#193549", "#087e83", "#b87928", "#a5483e"
plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.labelcolor": NAVY,
                     "text.color": NAVY, "axes.titleweight": "bold",
                     "figure.facecolor": "white", "axes.facecolor": "#f7fafb",
                     "savefig.facecolor": "white", "svg.fonttype": "none"})


def envelope():
    fig, ax = plt.subplots(figsize=(9, 5.3), layout="constrained")
    for f, col in zip(FREEBOARD, (TEAL, GOLD, RED)):
        ax.plot(WATER, [w + f + DEPTH for w in WATER], "o-", color=col,
                label=f"Trial freeboard {f:.1f} m", linewidth=2)
    ax.set(title="Minimum structural top under assumed water levels",
           xlabel="Hypothetical water elevation (m, assumed common MSL reference)",
           ylabel="Trial structural slab top (m)")
    ax.grid(alpha=.22)
    ax.legend(loc="upper left")
    fig.supxlabel("Illustrative scenarios only · survey datum realization and flood levels unverified", fontsize=9)
    return fig


def grades():
    fig, ax = plt.subplots(figsize=(9, 5.3), layout="constrained")
    left, right = read_proxies()
    runs = [10 + i * .5 for i in range(41)]
    rows = [trial(18, 1, DEPTH, left, right, r) for r in runs]
    ax.plot(runs, [r["left_grade_pct"] for r in rows], color=TEAL,
            label="Left approach, rising", linewidth=2)
    ax.plot(runs, [r["right_grade_pct"] for r in rows], color=RED,
            label="Right approach, falling", linewidth=2)
    ax.axhline(0, color=NAVY, linewidth=.8)
    ax.set(title="Approach grade sensitivity at one trial deck level",
           xlabel="Imposed horizontal approach length (m)",
           ylabel="Signed straight grade (%)")
    ax.grid(alpha=.22)
    ax.legend()
    fig.supxlabel("Water 18.0 m · freeboard 1.0 m · depth 1.4 m · printed labels used as hypothetical ties", fontsize=9)
    return fig


def profile():
    fig, ax = plt.subplots(figsize=(9, 5.3), layout="constrained")
    left, right = read_proxies()
    ax.plot([0, 20, 35, 55], [left, 20.4, 20.4, right], color=TEAL, lw=2.5,
            label="Trial structural top / approach line")
    ax.fill_between([20, 35], [19, 19], [20.4, 20.4], color="#8cb8c0", alpha=.65,
                    label="Trial structural depth 1.4 m")
    ax.plot([20, 35], [18, 18], "--", color=GOLD, lw=2, label="Hypothetical water 18.0 m")
    ax.annotate("", xy=(30, 19), xytext=(30, 18),
                arrowprops={"arrowstyle": "<->", "color": GOLD, "lw": 1.7})
    ax.text(31, 18.5, "1.0 m", color=GOLD, va="center", fontsize=10)
    ax.text(27.5, 19.7, "Trial depth\n1.4 m", ha="center", va="center", fontsize=10)
    ax.annotate("Soffit 19.0 m", xy=(22, 19), xytext=(6, 20.7),
                arrowprops={"arrowstyle": "->", "color": NAVY})
    ax.scatter([0, 55], [left, right], color=RED, zorder=5)
    ax.set(title="Illustrative longitudinal alignment · one trial",
           xlabel="Schematic distance (m) · imposed tie positions",
           ylabel="Elevation (m, assumed common reference)", ylim=(16.8, 21.5))
    ax.set_xticks([0, 20, 35, 55])
    ax.grid(alpha=.22)
    ax.legend(loc="lower center", fontsize=8, ncol=2)
    fig.supxlabel("Vertical scale exaggerated · straight grades only · not a surveyed or construction profile", fontsize=9)
    return fig


def main():
    figures = [("deck_level_envelope.svg", envelope), ("approach_grade.svg", grades),
               ("vertical_profile_concept.svg", profile)]
    with PdfPages(HERE / "Maraval_R34_Vertical_Review.pdf") as pdf:
        for name, build in figures:
            fig = build()
            fig.savefig(HERE / name, bbox_inches="tight")
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)


if __name__ == "__main__":
    main()
