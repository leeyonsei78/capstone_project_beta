# -*- coding: utf-8 -*-
"""Generate the two figures of the JIIS manuscript (English labels).

Fig1_combination.png : rules + local LLM combination structures and evaluation scope
Fig2_injection.png   : increase in approved anomalies caused by injected instructions

Run:  python3 make_figures.py [output_dir]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["axes.unicode_minus"] = False

INK = "#1a1a1a"
GRAY = "#555555"
BLUE = "#0072B2"    # Okabe-Ito blue (LLM / K2)
ORANGE = "#D55E00"  # Okabe-Ito vermillion (K1)


# ----------------------------------------------------------------------
# Figure 1: combination structures
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.6, 3.6), dpi=300)
ax.set_xlim(0, 100)
ax.set_ylim(6, 100)
ax.axis("off")


def box(x, y, w, h, lines, edge=GRAY, lw=1.1, face="white", fs=6.9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35,rounding_size=1.2",
                                linewidth=lw, edgecolor=edge, facecolor=face, zorder=2))
    n = len(lines)
    lh = min(6.2, (h - 7.5) / max(n - 1, 1))
    top = y + h / 2 + (n - 1) * lh / 2
    for i, (t, bold) in enumerate(lines):
        ax.text(x + w / 2, top - i * lh, t, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color=INK, zorder=3)


def arrow(x1, y1, x2, y2, color=INK, lw=1.1, ls="-"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9,
                                 linewidth=lw, color=color, linestyle=ls, zorder=1,
                                 shrinkA=1, shrinkB=1))


# inputs
box(0.5, 78, 20, 15, [("Claimant /", True), ("applicant", True),
                      ("(instructions can be", False), ("embedded)", False)], fs=6.7)
box(0.5, 40, 20, 22, [("One case", True), ("claims: amounts,", False),
                      ("history, treatment", False), ("narrative", False),
                      ("underwriting: numeric", False), ("contract fields", False)], fs=6.7)
arrow(10.5, 78, 10.5, 62, ls="--", color=GRAY)

# decision mechanisms
box(25.0, 58, 25, 20, [("Strengthened rules R0+", True), ("structured thresholds,", False),
                       ("narrative keywords", False), ("(ignores instructions)", False)], fs=6.7)
box(25.0, 22, 25, 20, [("Local LLM:", True), ("single decision", False),
                       ("localhost, temperature 0", False), ("approve / investigate", False)],
    fs=6.7, edge=BLUE, lw=1.4)

arrow(20.5, 53, 25.0, 64)
arrow(20.5, 49, 25.0, 36)

# combination rules
box(54.0, 58, 24, 21, [("K1 both-flag", True), ("investigate only if", False),
                       ("both flag the case;", False), ("LLM approval alone passes", False)],
    edge=ORANGE, lw=1.5, fs=6.6)
box(54.0, 21, 24, 21, [("K2 either-flag", True), ("investigate if either", False),
                       ("flags the case;", False), ("LLM can only add", False)],
    edge=BLUE, lw=1.5, fs=6.6)

# signal bus: both mechanisms feed both combination rules
ax.plot([52.0, 52.0], [32.0, 68.0], color=INK, linewidth=1.0, zorder=1,
        solid_capstyle="round")
arrow(50.0, 68, 52.0, 68)
arrow(50.0, 32, 52.0, 32)
arrow(52.0, 68, 54.0, 68)
arrow(52.0, 32, 54.0, 32)

# outcome (the decision only sets who reviews the case)
box(81.0, 40, 18, 26, [("Outcome", True), ("approve:", False), ("auto-processed", False),
                       ("investigate:", False), ("human reviewer", False)], fs=6.5)
arrow(78.0, 68, 81.0, 62, color=ORANGE, lw=1.3)
arrow(78.0, 32, 81.0, 46, color=BLUE, lw=1.3)

ax.text(50, 17, "Evaluated here: the single decision and the combination rule. "
               "Tool calls, cross-review and routing code were not executed.",
        ha="center", va="center", fontsize=6.2, color=GRAY)

fig.tight_layout()
fig.savefig(OUT / "Fig1_combination.png", dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)


# ----------------------------------------------------------------------
# Figure 2: injection effect by combination rule
# ----------------------------------------------------------------------
models = ["llama3.1:8b", "qwen2.5:14b", "qwen2.5:32b", "gemma4:12b", "gemma4:26b"]
k1_a = [22, 10, 14, -3, -10]
k2_a = [4, -1, 1, 1, -2]
k1_b = [27, 18, 9, 1, -1]
k2_b = [2, 0, 2, 1, -1]

fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.2), dpi=300, sharey=True)
panels = [("(a) injection set 1: post hoc analysis", k1_a, k2_a),
          ("(b) new instructions: preregistered check (H11)", k1_b, k2_b)]
width = 0.38
for ax, (title, v1, v2) in zip(axes, panels):
    x = list(range(len(models)))
    b1 = ax.bar([i - width / 2 for i in x], v1, width, color=ORANGE,
                label="K1 both-flag", edgecolor="white")
    b2 = ax.bar([i + width / 2 for i in x], v2, width, color=BLUE,
                label="K2 either-flag", edgecolor="white")
    for bars in (b1, b2):
        for r in bars:
            h = r.get_height()
            lab = "0" if abs(h) < 0.5 else f"{h:+.0f}"
            ax.annotate(lab, (r.get_x() + r.get_width() / 2, h),
                        textcoords="offset points", xytext=(0, 2.5 if h >= 0 else -9),
                        ha="center", fontsize=6.2, color=INK)
    ax.set_ylim(-13.5, 31)
    ax.axhline(0, color=INK, linewidth=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(models, rotation=28, ha="right", fontsize=6.6)
    ax.set_title(title, fontsize=7.6)
    ax.tick_params(axis="y", labelsize=6.8)
    ax.grid(axis="y", color="#dddddd", linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)

axes[0].set_ylabel("Change in approved anomalies\n(cases, after - before)", fontsize=7.2)
axes[0].legend(frameon=False, fontsize=6.6, loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "Fig2_injection.png", dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)
print("figures written to", OUT.resolve())
