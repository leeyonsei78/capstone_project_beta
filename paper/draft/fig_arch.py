# -*- coding: utf-8 -*-
"""그림: 계약심사 다중 에이전트 자율 심사 구조 (Part A). -> figures/fig_arch.png"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib.font_manager import FontProperties
import os

plt.rcParams["font.family"] = "Malgun Gothic"
plt.rcParams["axes.unicode_minus"] = False

# Okabe-Ito colorblind-safe
BLUE = "#0072B2"; GREEN = "#009E73"; ORANGE = "#E69F00"; RED = "#D55E00"; GREY = "#6b7280"
INK = "#1c1b19"

fig, ax = plt.subplots(figsize=(9.6, 5.0), dpi=300)
ax.set_xlim(0, 100); ax.set_ylim(0, 56); ax.axis("off")

def box(x, y, w, h, text, fc, ec, tc="#ffffff", fs=10.5, bold=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.4",
                 linewidth=1.4, facecolor=fc, edgecolor=ec, zorder=2))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", color=tc,
            fontsize=fs, fontweight=("bold" if bold else "normal"), zorder=3, linespacing=1.35)

def arrow(x1, y1, x2, y2, color=INK, style="-|>", lw=1.6):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=14,
                 linewidth=lw, color=color, zorder=1, shrinkA=2, shrinkB=2))

# top row
box(1, 44, 15, 8, "청약\n(요청)", "#ffffff", GREY, tc=INK, fs=10)
box(21, 44, 22, 8, "① 오케스트레이터", BLUE, BLUE)
box(50, 42, 28, 11, "② 언더라이팅\n서브에이전트 (LLM)\nassess_* 19종 → tier", BLUE, BLUE, fs=9.5)
box(83, 44, 15, 8, "③ 교차심사\n(경계·중위험)\n상향만", GREEN, GREEN, fs=8.5)

arrow(16, 48, 21, 48)
arrow(43, 48, 50, 48)
arrow(78, 48, 83, 48)
ax.text(64, 54.2, "tier = 모델(LLM)이 결정", ha="center", color=BLUE, fontsize=9, fontweight="bold")

# route gate
box(33, 28, 34, 7.5, "route = 코드가 결정  (모순 라우팅 불가)", ORANGE, ORANGE, tc=INK, fs=10)
arrow(64, 42, 55, 35.5, color=GREY)
arrow(90.5, 44, 62, 35.5, color=GREEN)

# three outcomes
box(2, 12, 28, 10, "정상·경계\n→ 자동승인\n(사람 개입 없음)", GREEN, GREEN, fs=9.5)
box(36, 12, 28, 10, "중위험\n→ 보완 1회\n(재차면 수동)", ORANGE, ORANGE, tc=INK, fs=9.5)
box(70, 12, 28, 10, "고위험·불명\n→ 수동심사\n(사람 확정)", RED, RED, fs=9.5)
arrow(42, 28, 16, 22, color=GREEN)
arrow(50, 28, 50, 22, color=ORANGE)
arrow(58, 28, 84, 22, color=RED)

# safety note
ax.text(50, 5.2, "구조화 결론 미제출 · 파싱 실패 · 반복 초과 → 전부 '수동심사'로 안전 수렴 (자동승인으로 새지 않음)",
        ha="center", va="center", color=RED, fontsize=9,
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#fdECE6", edgecolor=RED, linewidth=1))

os.makedirs("figures", exist_ok=True)
fig.savefig("figures/fig_arch.png", bbox_inches="tight", facecolor="white", dpi=300)
print("wrote figures/fig_arch.png")
