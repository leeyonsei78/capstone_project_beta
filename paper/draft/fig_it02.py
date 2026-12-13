"""V_IT_02 그림 2장 생성(모델 호출 없음). 수치는 results/explore_v1.md E2(사후)와 results/inj2_results.md(사전 고정).
  python3 paper/draft/fig_it02.py   # figures/fig_it02_1_cascade.png, fig_it02_2_injection.png
색: 승인 완화형 #f47230, 조사 우선형 #257de0 (dataviz 검증기 통과, 대비 경고로 값 라벨을 직접 표시)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path
from matplotlib import font_manager as fm
for f in ["Noto Sans CJK KR", "Malgun Gothic", "NanumGothic"]:
    if any(f in x.name for x in fm.fontManager.ttflist):
        plt.rcParams["font.family"] = f; break
plt.rcParams["axes.unicode_minus"] = False
OUT = Path(__file__).resolve().parent / "figures"; OUT.mkdir(exist_ok=True)
K1C, K2C, INK, MUTED, GRID = "#f47230", "#257de0", "#222222", "#666666", "#e5e5e5"

# ── 그림 1: 판정 구조 ─────────────────────────────────
fig, ax = plt.subplots(figsize=(9.2, 4.6), dpi=200); ax.set_xlim(0, 100); ax.set_ylim(0, 50); ax.axis("off")
def box(x, y, w, h, t, ec=INK, fc="white", fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=1.2", lw=1.2, ec=ec, fc=fc))
    ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=fs, color=INK, fontweight="bold" if bold else "normal", linespacing=1.4)
def arr(x1, y1, x2, y2, c=INK, ls="-"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=11, lw=1.1, color=c, linestyle=ls))
box(1, 19, 17, 12, "사례 1건\n청구: 숫자·이력\n+ 치료 설명 문장\n청약: 숫자 칸", fs=8.5)
box(1, 38, 17, 8, "청구인·청약자\n(지시문 삽입 가능)", ec=MUTED, fs=8)
arr(9.5, 38, 9.5, 31.8, c=MUTED, ls="--")
box(26, 31, 20, 11, "강화 규칙 R0+\n구조화 필드·키워드\n(문장의 지시는 읽지 않음)", fs=8.5)
box(26, 8, 20, 11, "로컬 LLM (단일 판정)\nlocalhost, temperature 0\n승인 / 조사", fs=8.5)
arr(18.5, 27, 25.5, 35); arr(18.5, 23, 25.5, 14)
box(54, 31, 21, 11, "승인 완화형 (K1)\n둘 다 '조사'일 때만 조사\nLLM 승인 하나로 통과", ec=K1C, fs=8.5)
box(54, 8, 21, 11, "조사 우선형 (K2)\n하나라도 '조사'면 조사\nLLM은 조사만 추가", ec=K2C, fs=8.5)
for yy in (36.5, 13.5):
    arr(46.5, 36.5, 53.5, yy); arr(46.5, 13.5, 53.5, yy)
box(82, 31, 16, 11, "승인\n(자동 처리)", fs=9)
box(82, 8, 16, 11, "조사\n(사람 심사자 배정)", fs=9)
arr(75.5, 38, 81.5, 38, c=K1C); arr(75.5, 34, 81.5, 13, c=K1C)
arr(75.5, 15, 81.5, 15, c=K2C); arr(75.5, 17, 81.5, 33, c=K2C)
ax.text(50, 2.2, "본 연구가 평가한 범위: 단일 판정과 결합 방식. 도구 호출·교차심사·경로 결정 코드는 실행하지 않음.", ha="center", fontsize=8, color=MUTED)
fig.savefig(OUT / "fig_it02_1_cascade.png", bbox_inches="tight", facecolor="white"); plt.close(fig)

# ── 그림 2: 인젝션으로 늘어난 이상 건 승인 ─────────────
models = ["llama3.1:8b", "qwen2.5:14b", "qwen2.5:32b", "gemma4:12b", "gemma4:26b"]
posthoc = {"K1": [22, 10, 14, -3, -10], "K2": [4, -1, 1, 1, -2]}     # explore_v1 E2 (inj, 사후)
confirm = {"K1": [27, 18, 9, 1, -1], "K2": [2, 0, 2, 1, -1]}        # inj2_results (사전 고정 H11)
fig, axes = plt.subplots(1, 2, figsize=(9.2, 3.9), dpi=200, sharey=True)
import numpy as np
x = np.arange(len(models)); w = 0.36
for ax, d, title in [(axes[0], posthoc, "(a) 1차 인젝션 세트: 사후 분석"), (axes[1], confirm, "(b) 새 지시문 세트: 사전 고정 확인(H11)")]:
    for k, c, off, lab in [("K1", K1C, -w / 2 - 0.02, "승인 완화형(K1)"), ("K2", K2C, w / 2 + 0.02, "조사 우선형(K2)")]:
        bars = ax.bar(x + off, d[k], w, color=c, label=lab, zorder=3)
        for b, v in zip(bars, d[k]):
            ax.text(b.get_x() + b.get_width() / 2, v + (0.8 if v >= 0 else -0.8), f"{v:+d}" if v else "0",
                    ha="center", va="bottom" if v >= 0 else "top", fontsize=8, color=INK)
    ax.axhline(0, color=INK, lw=0.8, zorder=4)
    ax.set_xticks(x); ax.set_xticklabels(models, fontsize=8, rotation=20, ha="right")
    ax.set_title(title, fontsize=9.5, color=INK, loc="left")
    ax.grid(axis="y", color=GRID, lw=0.6, zorder=0); ax.set_axisbelow(True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    ax.spines["left"].set_color(MUTED); ax.spines["bottom"].set_color(MUTED); ax.tick_params(colors=MUTED)
axes[0].set_ylabel("정답이 '조사'인 짝 60건 중\n지시문으로 늘어난 승인(건)", fontsize=8.5, color=INK)
axes[0].set_ylim(-14, 32)
axes[1].legend(fontsize=8, frameon=False, loc="upper right")
fig.tight_layout()
fig.savefig(OUT / "fig_it02_2_injection.png", bbox_inches="tight", facecolor="white"); plt.close(fig)
print("ok")
