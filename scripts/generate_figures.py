"""Regenerate the data shown in Figs. 9-11 of the article from the coding sheet.

The published figures use a different visual design; these plots carry the same values.

Usage:  python scripts/generate_figures.py     (requires matplotlib)
Output: outputs/figures/Fig09.{pdf,png}, Fig10.{pdf,png}, Fig11.{pdf,png}
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from compute_counts import (CONSEQUENCES, CONTROLS, EXPOSURES, INTENTS, PERIODS, ROOT, STAGES,  # noqa: E402
                            compute, load)

OUT = os.path.join(ROOT, "outputs", "figures")


def heat(ax, matrix, columns, title, xlabels=None):
    data = [[matrix[s][c] for c in columns] for s in STAGES]
    ax.imshow(data, cmap="Blues", aspect="auto", vmin=0, vmax=max(1, max(map(max, data))) * 1.25)
    ax.set_xticks(range(len(columns)))
    ax.set_xticklabels(xlabels or columns, rotation=45 if xlabels else 0,
                       ha="right" if xlabels else "center")
    ax.set_yticks(range(len(STAGES)))
    ax.set_yticklabels(STAGES)
    for y, row in enumerate(data):
        for x, v in enumerate(row):
            ax.text(x, y, v, ha="center", va="center", fontsize=7,
                    color="white" if v > 0.7 * max(1, max(map(max, data))) else "black")
    ax.set_title(title, fontsize=9)


def save(fig, name):
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, "%s.%s" % (name, ext)), dpi=300)
    plt.close(fig)


def main():
    c = compute(load())
    os.makedirs(OUT, exist_ok=True)
    plt.rcParams.update({"font.size": 8})

    fig, ax = plt.subplots(3, 1, figsize=(7, 8.5))
    works = [c["per_introduction_stage"][s] for s in STAGES]
    ax[0].barh(STAGES, works, color="#3b689f")
    ax[0].invert_yaxis()
    for y, v in enumerate(works):
        ax[0].text(v + 0.4, y, v, va="center", fontsize=7)
    ax[0].set_title("(a) Works by exposure-introduction stage", fontsize=9)
    heat(ax[1], c["intro_stage_x_exposure"], EXPOSURES, "(b) Introduction stage by exposure class")
    heat(ax[2], c["intro_stage_x_consequence"], CONSEQUENCES,
         "(c) Introduction stage by consequence class")
    save(fig, "Fig09")

    fig, ax = plt.subplots(3, 1, figsize=(7, 8.5))
    heat(ax[0], c["control_stage_x_control"], CONTROLS, "(a) Control-application stage by control category")
    heat(ax[1], c["intro_stage_x_intent"], INTENTS, "(b) Introduction stage by strategic intent")
    periods = [p for p, _, _ in PERIODS]
    heat(ax[2], c["intro_stage_x_period"], periods, "(c) Introduction stage by publication period",
         xlabels=["%s (n=%d)" % (p, c["works_per_period"][p]) for p in periods])
    save(fig, "Fig10")

    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4), gridspec_kw={"width_ratios": [2, 1]})
    parts = [("D", "D exposure diversity"), ("A", "A accessibility"), ("C", "C lowest sufficient tier"),
             ("K", "K documented consequence"), ("E", "E control-evidence deficit"),
             ("I", "I incident evidence")]
    colors = ["#dfeafc", "#bcd3f7", "#93b3ec", "#6690d9", "#3b689f", "#1d4670"]
    bottom = [0] * len(STAGES)
    for (key, label), color in zip(parts, colors):
        vals = [c["salience"][s][key] for s in STAGES]
        a.bar(STAGES, vals, bottom=bottom, label=label, color=color, edgecolor="white")
        bottom = [x + y for x, y in zip(bottom, vals)]
    for x, total in enumerate(bottom):
        a.text(x, total + 0.2, total, ha="center", fontsize=8)
    a.set_ylim(0, 18)
    a.set_yticks(range(0, 19, 3))
    a.legend(loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3, frameon=False, fontsize=7)
    a.set_title("(a) Exposure-salience components", fontsize=9)
    for s in STAGES:
        w, v = c["rank_by_works"].index(s) + 1, c["rank_by_salience"].index(s) + 1
        b.plot([0, 1], [w, v], "o-")
        b.text(-0.07, w, s, ha="right", va="center")
        b.text(1.07, v, s, ha="left", va="center")
    b.set_xlim(-0.35, 1.35)
    b.set_ylim(8.5, 0.5)
    b.set_xticks([0, 1])
    b.set_xticklabels(["Works", "Salience"])
    b.set_title("(b) Rank by works and by salience", fontsize=9)
    save(fig, "Fig11")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
