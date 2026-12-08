"""Generate the V9 figures from the documented design and reanalysis JSON."""

import json
from pathlib import Path

import matplotlib.pyplot as plt


HERE = Path(__file__).resolve().parent
OUT = HERE / "figures"


def framework():
    fig, ax = plt.subplots(figsize=(10.4, 4.55))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    bands = (
        (0.82, "#E1EFF8", "A  Paired decision benchmark",
         "294 synthetic cases (314 with A3)  →  R0 / R1 / R2 vs blind LLM\n"
         "Matched case IDs  •  false negatives and false positives  •  exploratory routing replay"),
        (0.52, "#F3EFE1", "B  Auxiliary prompt-condition study",
         "Same requested model: blind replicates vs expanded context vs threshold instruction\n"
         "Repository-accessible session: excluded from valid comparisons"),
        (0.22, "#E8F2E5", "C  Separate 90-case execution audit",
         "Enriched application inputs  →  orchestrator  →  underwriting  →  conditional reviewers\n"
         "Observe calls and route values; production writes disabled; no accuracy denominator"),
    )
    from matplotlib.patches import FancyBboxPatch

    for y, color, title, body in bands:
        ax.add_patch(FancyBboxPatch(
            (0.035, y - 0.115), 0.93, 0.24,
            boxstyle="round,pad=0.012,rounding_size=0.016",
            facecolor=color, edgecolor="#405261", linewidth=1.1,
        ))
        ax.text(0.063, y + 0.065, title, fontsize=15, weight="bold", va="center")
        ax.text(0.063, y - 0.025, body, fontsize=11.8, va="center", linespacing=1.5)
    fig.savefig(OUT / "fig_v9_framework.png", dpi=300, facecolor="white")
    plt.close(fig)


def errors():
    path = HERE.parent / "eval" / "review" / "results" / "v9_reanalysis.json"
    result = json.loads(path.read_text(encoding="utf-8"))
    primary = result["metrics"]["primary"]
    arms = [
        ("Legacy R0", primary["legacy_rules"]),
        ("Structured R1", primary["structured_rules"]),
        ("Lexicon R2", primary["structured_text_rules"]),
        ("R2 + subtype cues", result["subtype_rule_sensitivity"]["primary"]),
        ("Blind LLM", primary["gpt5_5_blind"]),
        ("Targeted replay", result["exploratory_cascade"]["metrics"]),
    ]
    names, rows = zip(*arms)
    y = list(range(len(names)))
    fig, ax = plt.subplots(figsize=(10.1, 4.5))
    fig.subplots_adjust(left=0.25, right=0.96, top=0.96, bottom=0.25)
    for key, offset, shade, hatch, label in [
        ("fn", -0.17, "#86AEC7", "////", "Missed referrals (of 153)"),
        ("fp", 0.17, "#DDC699", "", "Unnecessary referrals (of 141)"),
    ]:
        values = [row[key] for row in rows]
        bars = ax.barh([v + offset for v in y], values, height=0.31,
                       color=shade, hatch=hatch, edgecolor="#233645", label=label)
        ax.bar_label(bars, labels=[str(v) for v in values], padding=4, fontsize=10)
    ax.set_yticks(y, names, fontsize=11)
    ax.invert_yaxis()
    ax.set_xlim(0, 80)
    ax.set_xlabel("Cases", fontsize=11)
    ax.grid(axis="x", linestyle=":", alpha=0.35)
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="upper center", bbox_to_anchor=(0.50, -0.23), ncol=2, frameon=False, fontsize=10)
    fig.savefig(OUT / "fig_v9_errors.png", dpi=300, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    framework()
    errors()
