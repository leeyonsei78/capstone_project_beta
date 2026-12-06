# -*- coding: utf-8 -*-
"""그림 1(V8). 평가 프레임워크 — 규칙 기준선과 LLM 판정 계층의 짝비교, C1–C4 맥락 조건,
그리고 별도의 치아보험 90건 3중 에이전트 실행·안전성 감사.

V7 그림(fig_v7_framework.png)에서 B1–B3로 남아 있던 조건명을 본문·표 6과 같은 C1–C4로
고치고(C3 운영점 보정 추가), 90건 감사 블록을 넣어 다시 그린다.
박스 크기는 렌더된 텍스트의 실제 크기를 재서 정하므로 글자가 상자 밖으로 넘치지 않는다.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from matplotlib import font_manager

for cand in ["/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.otf",
             "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Bold.otf"]:
    try:
        font_manager.fontManager.addfont(cand)
    except Exception:
        pass
plt.rcParams["font.family"] = "Noto Sans CJK KR"
plt.rcParams["axes.unicode_minus"] = False

BLUE = "#3A6FA8"; TAN = "#C08A4E"; GREEN = "#2E8B6F"; GREY = "#5F6672"; PURPLE = "#6B5B95"
FACE = {"blue": "#E8F0F9", "tan": "#FBF1E4", "green": "#E7F4EE", "grey": "#F2F3F5", "purple": "#F0EDF7"}

fig, ax = plt.subplots(figsize=(12, 7), dpi=200)
ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
renderer = None


def _renderer():
    global renderer
    if renderer is None:
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
    return renderer


def box(x0, x1, y_top, title, lines, color, face, title_size=11.0, body_size=8.4,
        ls="solid", pad=2.2):
    cx = (x0 + x1) / 2
    t = ax.text(cx, y_top - 1.4, title, ha="center", va="top", fontsize=title_size,
                color="#1a1a1a", zorder=4, fontweight="bold")
    size = body_size
    b = None
    while True:
        if b is not None:
            b.remove()
        b = ax.text(cx, y_top - 1.4, "\n".join(lines) if lines else "", ha="center", va="top",
                    fontsize=size, color="#222222", linespacing=1.42, zorder=4)
        _renderer()
        w = b.get_window_extent(renderer).width
        limit = (x1 - x0 - 2 * pad) * ax.transData.transform((1, 0))[0] - ax.transData.transform((0, 0))[0]
        if w <= limit or size < 6.6:
            break
        size -= 0.25
    # 제목과 본문을 한 덩어리로 배치
    tb = t.get_window_extent(renderer)
    inv = ax.transData.inverted()
    title_h = inv.transform((0, tb.height))[1] - inv.transform((0, 0))[1]
    b.set_position((cx, y_top - 2.6 - title_h))
    _renderer()
    bb = b.get_window_extent(renderer)
    y0 = ax.transData.inverted().transform((0, bb.y0))[1] - pad
    ax.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y_top - y0,
                                boxstyle="round,pad=0.28,rounding_size=1.0",
                                linewidth=1.5, edgecolor=color, facecolor=face,
                                linestyle=ls, zorder=2))
    return y0


def arrow(p1, p2, style="arc3,rad=0", color="#333333", ls="solid"):
    ax.add_patch(FancyArrowPatch(p1, p2, arrowstyle="-|>", mutation_scale=15, linewidth=1.4,
                                 color=color, linestyle=ls, connectionstyle=style,
                                 shrinkA=1, shrinkB=1, zorder=3))


ax.text(50, 98.6, "그림 1. 평가 프레임워크 — 규칙 기준선과 LLM 판정 계층의 짝비교, 그리고 맥락 조건(C1–C4)의 분리",
        ha="center", va="top", fontsize=13.0)

b_case = box(1.5, 24.5, 91, "평가 사례 (동결)", [
    "합성 사례 314건",
    "청구 224 / 청약 90",
    "(소액 60·고액 90·복잡 74)",
    "",
    "정답 라벨·이상 유형 심음",
    "프롬프트 인젝션 11건",
    "",
    "주 분석 = A3 제외 294건",
], BLUE, FACE["blue"])

b_a = box(29.5, 57.5, 91, "팔 A — 규칙 기준선", [
    "R1 금액상한 · R2 중복",
    "R3 분할 · R4 조기청구",
    "계약 tier-1(담보 2개 즉시승인)",
    "구조화된 값만 사용",
], TAN, FACE["tan"])

b_b = box(29.5, 57.5, 69.2, "팔 B — LLM 판정 계층", [
    "(사례당 1회, 승인/조사)",
    "C1 블라인드 — 주 결과",
    "C2 확장 맥락 — 탐색적",
    "C3 운영점 보정 — 민감도",
    "C4 세션 — 잠재적 유출(제외)",
    "→ 정답·생성 코드·채점 기준",
    "접근 가능성으로 유출 판정(3.6절)",
], GREEN, FACE["green"])

b_score = box(61, 79, 91, "채점", [
    "정확도·재현율·특이도",
    "누수(FN)·과잉 조사(FP)",
    "McNemar 대응표본 검정",
    "비용모형 L = w·누수 + 과잉",
], GREY, FACE["grey"])

box(81.5, 98.5, 91, "공정 1 — 규칙 대 LLM", ["동일 사례 짝비교"], "#333333", "white", body_size=8.4)
box(81.5, 98.5, 80, "공정 2 — 맥락 유무", ["C1·C2 대 C4"], "#333333", "white", body_size=8.4)
box(81.5, 98.5, 69, "공정 3 — 모델 민감도", ["부차적 결과"], "#333333", "white", body_size=8.4)

b_audit = box(29.5, 79, 38.6, "별도 검증 — 치아보험 90건 3중 에이전트 실행·안전성 감사", [
    "오케스트레이터 심사 위임 90/90",
    "→ 언더라이팅 서브에이전트 전체 경로 90/90",
    "→ 경계·중위험 한정 교차심사 36/90",
    "등급 53·18·14·4·1 / 경로 67·18·5",
    "교차심사 상향 9 · fallback 1 · 오류 0",
    "GPT-4o 535회 · 시드 20261206 · 10.3초",
    "정확도 실험이 아니라 실행·안전성 감사",
], PURPLE, FACE["purple"], ls="dashed")

# 화살표
arrow((24.5, 82), (29.5, 82))
arrow((24.5, 60), (29.5, 60))
arrow((57.5, 82), (61, 82))
arrow((57.5, 57), (61, 73), "angle,angleA=0,angleB=90")
arrow((79, 86), (81.5, 86))
arrow((79, 79), (81.5, 79), "angle,angleA=0,angleB=90")
arrow((79, 71), (81.5, 71), "angle,angleA=0,angleB=90")
arrow((13, b_case), (13, 24), color=GREY, ls=(0, (4, 3)))
arrow((13, 24), (29, 24), color=GREY, ls=(0, (4, 3)))
ax.text(13.8, 25.2, "청약 90건", ha="left", va="bottom", fontsize=8.0, color=GREY)

ax.text(50, 0.8, "주. C4는 정답 라벨·생성 코드·채점 기준이 있는 저장소에 접근 가능했으므로 잠재적 정답 유출 조건으로 분류하고 주 결과에서 제외한다(3.6절).\n"
                 "90건 감사는 314건 정확도 실험과 별개의 실행·안전성 감사이며, 그 정확도 수치에 합산하지 않는다(3.1절·표 3).",
        ha="center", va="bottom", fontsize=8.2, color="#333333", linespacing=1.5)

plt.savefig("/workspace/tmp/v8fix/fig_v8_framework.png", bbox_inches="tight", pad_inches=0.12, facecolor="white")
print("saved", "case",round(b_case,1),"A",round(b_a,1),"B",round(b_b,1),"score",round(b_score,1),"audit",round(b_audit,1))
