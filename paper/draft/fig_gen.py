# -*- coding: utf-8 -*-
"""Generate Figure 1 (cascade architecture) and Figure 2 (Exp2 terms accuracy) for the KCI paper."""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.font_manager as fm
from pathlib import Path

# Korean font
for cand in [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\malgunsl.ttf"]:
    if Path(cand).exists():
        fm.fontManager.addfont(cand)
        matplotlib.rcParams["font.family"] = fm.FontProperties(fname=cand).get_name()
        break
matplotlib.rcParams["axes.unicode_minus"] = False

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
OUT.mkdir(parents=True, exist_ok=True)

INK = "#1a1a1a"
GRAY = "#555555"
LIGHT = "#f2f2f2"
ACCENT = "#0072B2"   # LLM box accent (Okabe-Ito blue)

# ── Figure 1: cascade architecture ───────────────────────────────
fig, ax = plt.subplots(figsize=(9.2, 4.4))
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")

def box(x, y, w, h, lines, edge=GRAY, lw=1.4, face="white", title_bold=True, fs=10.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=2",
                                linewidth=lw, edgecolor=edge, facecolor=face))
    cx, cy = x + w / 2, y + h / 2
    n = len(lines)
    lh = 5.0  # line height in data units (canvas is 0..100)
    for i, (t, bold, size) in enumerate(lines):
        yy = cy + (n - 1) * lh / 2 - i * lh
        ax.text(cx, yy, t, ha="center", va="center", fontsize=size,
                fontweight="bold" if bold else "normal", color=INK)

def arrow(x1, y1, x2, y2, label=None, lx=None, ly=None, color=GRAY):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=16,
                                 linewidth=1.6, color=color))
    if label:
        ax.text(lx, ly, label, ha="center", va="center", fontsize=8.5, color=GRAY,
                style="italic")

YM = 62  # main row center
# A
box(1, YM-9, 15, 18, [("상신 건", True, 11), ("(escalated)", False, 8)])
# B rule engine
box(22, YM-13, 23, 26, [("① 결정론적 규칙엔진", True, 10.5), ("금액·중복·분할·면책", False, 9),
                        ("객관·감사가능·무비용", False, 9)])
# C LLM (accent)
box(52, YM-13, 24, 26, [("② LLM 2차", True, 10.5), ("승인 / 조사(보완) / 부지급", False, 9),
                        ("텍스트 잔여만 — 고재현율", False, 9), ("보수적 필터", False, 9)],
    edge=ACCENT, lw=2.2, face="#eaf2fb")
# D human
box(83, YM-9, 15, 18, [("③ 사람", True, 11), ("확정", True, 11)])
# E auto decision (branch below B)
box(22, 12, 23, 16, [("자동 1차 결정 (STP)", True, 9.5), ("구조화 필드로 해결", False, 8.5)],
    face=LIGHT, edge=GRAY)

arrow(16, YM, 22, YM)
arrow(45, YM, 52, YM, "잔여: 자유텍스트·약관", 48.5, YM+6)
arrow(76, YM, 83, YM)
arrow(33.5, YM-13, 33.5, 28, "구조화로 해결", 44.5, 44)

fig.tight_layout()
fig.savefig(OUT / "fig1_cascade.png", dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)

# ── Figure 2: Exp2 terms accuracy (grouped bar) ──────────────────
conds = ["T0\n(약관 미제공)", "T1\n(깔끔한 조항)", "T2\n(실제 약관 원문)"]
models = ["gpt-4o", "gpt-4o-mini", "Qwen-14B"]
colors = ["#0072B2", "#E69F00", "#009E73"]  # validated Okabe-Ito
data = {
    "gpt-4o":      [37, 88, 69],
    "gpt-4o-mini": [33, 67, 35],
    "Qwen-14B":    [7, 48, 33],
}
import numpy as np
x = np.arange(len(conds)); w = 0.26
fig, ax = plt.subplots(figsize=(8.2, 4.6))
for i, m in enumerate(models):
    bars = ax.bar(x + (i - 1) * w, data[m], w, label=m, color=colors[i],
                  edgecolor="white", linewidth=0.8, zorder=3)
    for b, v in zip(bars, data[m]):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v}", ha="center", va="bottom",
                fontsize=9, color=INK, fontweight="bold")
ax.set_xticks(x); ax.set_xticklabels(conds, fontsize=10)
ax.set_ylabel("3분류 판정 정확도 (%)", fontsize=10.5)
ax.set_ylim(0, 100)
ax.axhline(33.3, color=GRAY, ls="--", lw=1.0, zorder=1)
ax.text(0.5, 31.0, "우연 수준 33%", ha="center", va="top", fontsize=8.5, color=GRAY, style="italic")
ax.legend(frameon=False, fontsize=9.5, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.02))
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color(GRAY)
ax.tick_params(colors=GRAY); ax.yaxis.label.set_color(INK)
ax.set_axisbelow(True); ax.grid(axis="y", color="#e6e6e6", lw=0.8, zorder=0)
fig.tight_layout()
fig.savefig(OUT / "fig2_terms_accuracy.png", dpi=300, bbox_inches="tight", facecolor="white")
plt.close(fig)

print("wrote fig1_cascade.png and fig2_terms_accuracy.png to", OUT)
