"""Generate the V9.1 PRISMA flow figure (Korean and English) from the screening record.

Counts are taken from `paper/design/v9_literature_screening.md`:
    identified 170 (Crossref 7 x 20 + arXiv 2 x 15)
    duplicate identifiers removed 1 -> 169 screened at title/abstract
    excluded as out of scope 108 -> 61 retained
    not enrolled at this stage 51 -> 10 included through the search path
    supplementary records from the prior corpus 14
    included in the evidence map 24 (18 journal/conference, 6 preprint/working paper)

    python paper/draft/make_v9_1_prisma_figure.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"

BOX_W = 0.55
X_MAIN = 0.17
X_SIDE = 0.855
H = 0.092
STEP = 0.140

KO = [
    ("identified", "식별", "Crossref 7개 질의 × 상위 20건 = 140\narXiv 2개 질의 × 상위 15건 = 30", "170건"),
    ("dup", "중복 제거", "동일 DOI 1건", "169건\n(제목·초록 선별 대상)"),
    ("excl", "제목·초록 단계 배제", "가격·준비금 예측만, 무관한 범용 LLM 평가,\n청구 전달만, 법리 중심", "108건 배제"),
    ("keep", "선별 통과", "보험 심사와 관련될 수 있는 기록", "61건"),
    ("enrol", "증거 지도 편입", "검색 경로 포함", "10건"),
    ("supp", "보충 경로", "이전 초안에서 확인한 관련 문헌", "14건"),
    ("final", "증거 지도 포함", "학술지·학술회의 18건\n프리프린트·워킹페이퍼 6건", "24건"),
]
KO_SIDE = {
    "keep": "미편입 51건\n(적격성 미확인)",
}

EN = [
    ("identified", "Identification", "Crossref: 7 queries x top 20 = 140\narXiv: 2 queries x top 15 = 30", "170 records"),
    ("dup", "Duplicate removal", "one identical DOI", "169 records\nscreened"),
    ("excl", "Title/abstract exclusion", "pricing or reserving only, generic LLM\nevaluation, claim transmission, legal doctrine", "108 excluded"),
    ("keep", "Retained after screening", "records possibly bearing on insurance review", "61 records"),
    ("enrol", "Enrolled from the search", "included through the search path", "10 records"),
    ("supp", "Supplementary path", "related work carried over from the prior corpus", "14 records"),
    ("final", "Included in the evidence map", "18 journal or conference works\n6 preprints or working papers", "24 works"),
]
EN_SIDE = {
    "keep": "51 not enrolled\n(eligibility\nnot established)",
}


def draw(labels, side, out_name):
    plt.rcParams["font.family"] = ["Noto Sans CJK KR", "DejaVu Sans"]
    fig, ax = plt.subplots(figsize=(9.6, 7.4))
    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ys = [0.925 - i * STEP for i in range(len(labels))]
    for (key, title, body, count), y in zip(labels, ys):
        ax.add_patch(FancyBboxPatch(
            (X_MAIN, y - H / 2), BOX_W, H,
            boxstyle="round,pad=0.008,rounding_size=0.012",
            facecolor="#F4F7FA" if key not in ("final",) else "#E8F2E5",
            edgecolor="#405261", linewidth=1.0,
        ))
        ax.text(X_MAIN + 0.016, y + 0.024, title, fontsize=10.2, va="center")
        ax.text(X_MAIN + 0.016, y - 0.024, body, fontsize=8.0, va="center", linespacing=1.3)
        ax.text(X_SIDE, y, count, fontsize=10.2, weight="bold", va="center", ha="center",
                bbox=dict(boxstyle="round,pad=0.35", facecolor="white", edgecolor="#7A8A99"))
        if key in side:
            ax.text(X_SIDE, y - 0.050, side[key], fontsize=7.0,
                    color="#405261", va="center", ha="center", linespacing=1.3)

    for a, b in zip(ys[:-1], ys[1:]):
        ax.annotate("", xy=(X_MAIN + BOX_W / 2, b + H / 2 + 0.002), xytext=(X_MAIN + BOX_W / 2, a - H / 2 - 0.002),
                    arrowprops=dict(arrowstyle="-|>", color="#405261", linewidth=1.1,
                                    mutation_scale=11, shrinkA=0, shrinkB=0))
    fig.savefig(OUT / out_name, dpi=300, facecolor="white")
    plt.close(fig)
    print("wrote", OUT / out_name)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    draw(KO, KO_SIDE, "fig_v9_1_prisma_ko.png")
    draw(EN, EN_SIDE, "fig_v9_1_prisma_en.png")
